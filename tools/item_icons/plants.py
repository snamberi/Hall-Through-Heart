"""Herbs, mushrooms, crops and seeds, each drawn on its own."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import WOOD, LEATHER, WHITE

STEM = "4a8a3a"
LEAF = "5aa040"


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _float(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


def _leaf(icon, base, tip, width, colour=LEAF):
    (x0, y0), (x1, y1) = base, tip
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), x1 - x0
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n * width, ny / n * width
    icon.poly([(x0, y0), (mx + nx, my + ny), (x1, y1), (mx - nx, my - ny)], ramp(colour))
    icon.line([(x0, y0), (mx, my)], 1, [ramp(colour)[3]] * 5)


# ================================================================ herbs

@item("healing_herb")
def healing_herb():
    # A bunch of broad green healing leaves tied at the stems with twine.
    icon = Icon()
    for (tip, w) in (((6, 5), 3), ((16, 2), 3.5), ((26, 5), 3), ((10, 10), 2.5), ((23, 11), 2.5)):
        _leaf(icon, (16, 22), tip, w)
    icon.line([(16, 21), (16, 29)], 2, ramp(STEM))
    icon.rect((13, 22, 19, 24), ramp("c8a870"))
    return icon


@item("mana_flower")
def mana_flower():
    # A blue star-shaped flower with a bright centre, humming with little
    # motes of light.
    icon = Icon()
    icon.line([(16, 16), (15, 29)], 1, ramp(STEM))
    _leaf(icon, (15, 25), (8, 21), 2)
    for a in range(5):
        ang = math.radians(-90 + a * 72)
        _leaf(icon, (16, 13), (16 + math.cos(ang) * 10, 13 + math.sin(ang) * 10), 3, "5a7ae8")
    icon.ellipse((13, 10, 19, 16), ramp("c8f0ff"))
    _float(icon, [(4, 6), (27, 4), (28, 18), (3, 18)], "a8d8ff")
    return icon


@item("frost_lily")
def frost_lily():
    # A white lily with pale blue tips, frost crystals on its petals.
    icon = Icon()
    icon.line([(16, 17), (16, 29)], 1, ramp(STEM))
    _leaf(icon, (16, 26), (24, 20), 2)
    for (tip, w) in (((6, 8), 3), ((16, 3), 3), ((26, 8), 3), ((10, 15), 2.5), ((22, 15), 2.5)):
        _leaf(icon, (16, 15), tip, w, "e8f4fc")
    for (x, y) in ((6, 8), (16, 3), (26, 8)):
        icon.dots([(x, y), (x, y + 1)], (140, 200, 240))
    icon.ellipse((14, 12, 18, 16), ramp("f0e070"))
    return icon


@item("bloodcap")
def bloodcap():
    # A bell-shaped mushroom the red of a wound, a pale stalk, a few
    # darker spots.
    icon = Icon()
    icon.rect((14, 15, 18, 28), ramp("e8dcc8"))
    icon.poly([(6, 18), (9, 7), (16, 3), (23, 7), (26, 18), (21, 16), (16, 18), (11, 16)], ramp("b8202e"))
    icon.dots([(12, 9), (19, 11), (15, 13)], (110, 10, 20))
    icon.dots([(11, 7), (12, 6)], (255, 160, 170))
    return icon


@item("poison_mushroom")
def poison_mushroom():
    # A toadstool: a broad purple cap with white warts, a ringed stalk.
    icon = Icon()
    icon.rect((14, 14, 18, 28), ramp("e8e0d0"))
    icon.rect((12, 19, 20, 20), ramp("d8ccb4"))
    icon.ellipse((3, 5, 29, 18), ramp("8a3aa8"))
    for (x, y) in ((9, 9), (15, 7), (21, 9), (12, 13), (19, 13), (25, 12), (6, 13)):
        icon.dots([(x, y), (x + 1, y)], (250, 246, 240))
    return icon


@item("spore_cap")
def spore_cap():
    # A squat yellow-green cap on a short stalk, its gills puffing a cloud
    # of spores up into the air.
    icon = Icon()
    icon.rect((13, 20, 19, 29), ramp("e0d8c0"))
    icon.ellipse((4, 12, 28, 25), ramp("a8a840"))
    icon.rect((6, 21, 26, 22), ramp("6a6a2a"))
    for (x, y) in ((10, 15), (16, 14), (22, 16), (13, 18), (19, 19)):
        icon.dots([(x, y)], (220, 220, 140))
    for (x, y, r) in ((16, 7, 3), (9, 6, 2), (23, 6, 2), (6, 2, 1), (26, 2, 1), (16, 1, 1)):
        icon.ellipse((x - r, y - r, x + r, y + r), ramp("d8e070"))
    return icon


@item("glowshroom")
def glowshroom():
    # Three teal mushrooms glowing from inside, light spots on their caps.
    icon = Icon()
    for (x, y, r, h) in ((10, 15, 5, 12), (21, 12, 6, 15), (15, 21, 4, 8)):
        icon.rect((x - 1, y, x + 1, y + h), ramp("d8f0e8"))
        icon.ellipse((x - r, y - r + 1, x + r, y + 2), ramp("3ad0b0"))
        icon.dots([(x - 1, y - r + 3), (x + 2, y - 1)], (200, 255, 240))
    _float(icon, [(4, 6), (28, 4), (27, 22), (4, 24)], "a0ffe0")
    return icon


@item("desert_aloe")
def desert_aloe():
    # A rosette of thick spiky aloe leaves, pale-spotted, one cut leaf
    # weeping clear sap.
    icon = Icon()
    for (tip, w) in (((4, 10), 2.5), ((10, 3), 2.5), ((22, 3), 2.5), ((28, 10), 2.5), ((16, 2), 2.5), ((6, 20), 2), ((26, 20), 2)):
        _leaf(icon, (16, 26), tip, w, "6aa078")
    icon.ellipse((10, 22, 22, 30), ramp("b88a5a"))
    icon.dots([(9, 9), (21, 8), (14, 7), (25, 13)], (200, 230, 200))
    icon.dots([(16, 3), (16, 4)], (220, 255, 240))
    return icon


@item("emberbloom")
def emberbloom():
    # A flower whose petals are tongues of flame, glowing orange, a dark
    # charred stem.
    icon = Icon()
    icon.line([(16, 16), (16, 29)], 1, ramp("5a3a2a"))
    _leaf(icon, (16, 25), (24, 21), 2, "8a5a2a")
    for (tip, col) in (((8, 5), "ff8a3a"), ((16, 2), "ffd060"), ((24, 5), "ff8a3a"), ((10, 13), "f05a2a"), ((22, 13), "f05a2a")):
        _leaf(icon, (16, 14), tip, 3, col)
    icon.ellipse((13, 10, 19, 16), ramp("fff0b0"))
    _float(icon, [(6, 2), (26, 1), (16, 0)], "ffb040")
    return icon


@item("void_bloom")
def void_bloom():
    # A black-violet flower that grows toward nothing: its petals curl
    # inward round an empty dark eye with a single star.
    icon = Icon()
    icon.line([(16, 18), (15, 29)], 1, ramp("3a2a4a"))
    _leaf(icon, (15, 26), (8, 22), 2, "4a3a5a")
    for a in range(6):
        ang = math.radians(a * 60)
        _leaf(icon, (16, 12), (16 + math.cos(ang) * 11, 12 + math.sin(ang) * 10), 3, "6a42b0")
    icon.ellipse((12, 8, 20, 16), ramp("140a20"))
    icon.dots([(16, 12)], WHITE)
    _float(icon, [(3, 4), (29, 6), (28, 22)], "b090ff")
    return icon


@item("saltweed")
def saltweed():
    # A tangle of grey-green succulent stems crusted with white salt.
    icon = Icon()
    t = ramp("8aa088")
    for (a, b) in (((16, 29), (8, 6)), ((16, 29), (16, 3)), ((16, 29), (25, 7)), ((16, 29), (4, 16)), ((16, 29), (28, 16))):
        icon.line([a, b], 3, t)
    icon.scatter(set(icon.colour), WHITE, 0.18, 5)
    return icon


@item("rare_root")
def rare_root():
    # A knotted pale root twisting like a little figure, hair roots
    # trailing.
    icon = Icon()
    t = ramp("d8b888")
    icon.line([(16, 4), (14, 12), (18, 18), (15, 25)], 5, t)
    icon.line([(15, 14), (7, 17)], 2, t)
    icon.line([(17, 16), (25, 13)], 2, t)
    for (a, b) in (((15, 25), (11, 30)), ((15, 25), (19, 30)), ((7, 17), (3, 20)), ((25, 13), (29, 15))):
        icon.line([a, b], 1, [t[3]] * 5)
    _leaf(icon, (16, 4), (12, 0), 2)
    _leaf(icon, (16, 4), (21, 1), 2)
    return icon


@item("sunroot")
def sunroot():
    # A plump golden root that glows faintly, its leafy top bright green.
    icon = Icon()
    icon.poly([(10, 10), (22, 10), (21, 20), (17, 29), (14, 29), (11, 20)], ramp("f0c040"))
    for y in (14, 18, 22):
        icon.line([(12, y), (16, y + 1)], 1, ramp("c89020"))
    for tip in ((9, 2), (16, 1), (23, 2)):
        _leaf(icon, (16, 10), tip, 2.5)
    _float(icon, [(6, 14), (26, 14), (8, 24), (24, 24)], "ffe890")
    return icon


# ================================================================ crops

@item("wheat")
def wheat():
    # A sheaf of three golden wheat ears with long whiskers, tied with
    # twine round their stalks.
    icon = Icon()
    t = ramp("e8c060")
    for (top, bot) in (((8, 3), (13, 30)), ((16, 1), (16, 30)), ((24, 3), (19, 30))):
        icon.line([(top[0], top[1] + 10), bot], 2, ramp("d8b050"))
        x, y = top
        icon.ellipse((x - 3, y, x + 3, y + 12), t)
        for k in range(5):
            icon.dots([(x - 1, y + 2 + k * 2), (x + 1, y + 3 + k * 2)], t[3])
        icon.line([(x, y), (x - 1, y - 3)], 1, [t[0]] * 5)
    icon.rect((11, 20, 21, 22), ramp("a87a40"))
    return icon


@item("potato")
def potato():
    # Two brown potatoes with eyes, a little earth on them.
    icon = Icon()
    t = ramp("b8905a")
    icon.ellipse((3, 13, 19, 27), t)
    icon.ellipse((14, 8, 29, 22), t)
    for (x, y) in ((8, 18), (12, 22), (19, 13), (24, 16), (21, 18)):
        icon.dots([(x, y)], t[4])
    icon.dots([(6, 16), (17, 11)], t[0])
    return icon


@item("pumpkin")
def pumpkin():
    # A round orange pumpkin with deep ribs and a curled stalk.
    icon = Icon()
    t = ramp("e07a2a")
    icon.ellipse((3, 8, 29, 28), t)
    for x in (9, 16, 23):
        icon.line([(x, 10), (x + (0 if x == 16 else (1 if x > 16 else -1)), 26)], 1, [t[3]] * 5)
    icon.line([(16, 9), (17, 3)], 2, ramp("5a7a3a"))
    icon.line([(17, 3), (21, 4)], 1, ramp("5a7a3a"))
    icon.dots([(7, 13), (8, 12)], (255, 200, 140))
    return icon


@item("carrot")
def carrot():
    # A long orange carrot on the diagonal, ringed, with leafy green tops.
    icon = Icon()
    t = ramp("f07a2a")
    icon.poly([(17, 9), (23, 15), (6, 28), (5, 27)], t)
    for k in range(3):
        icon.line([(15 - k * 3, 14 + k * 3), (17 - k * 3, 16 + k * 3)], 1, [t[3]] * 5)
    for tip in ((22, 2), (28, 6), (27, 2)):
        _leaf(icon, (20, 12), tip, 1.6)
    return icon


# ================================================================= seeds

@item("wheat_seeds")
def wheat_seeds():
    # A small cloth bag open at the top, full of golden grain.
    icon = Icon()
    icon.poly([(7, 12), (25, 12), (28, 28), (4, 28)], ramp("d8c8a0"))
    icon.ellipse((7, 9, 25, 15), ramp("e8c060"))
    icon.scatter(set(p for p in icon.colour if p[1] <= 14), _c("c89a30"), 0.3, 2)
    icon.line([(8, 16), (24, 16)], 1, ramp("8a6a40"))
    return icon


@item("carrot_seeds")
def carrot_seeds():
    # A folded paper seed packet with a carrot painted on its front.
    icon = Icon()
    icon.rect((7, 4, 25, 28), ramp("f0e6d0"))
    icon.rect((7, 4, 25, 7), ramp("d8c8a8"))
    icon.poly([(14, 11), (19, 11), (17, 24), (16, 24)], ramp("f07a2a"))
    for tip in ((13, 7), (16, 7), (20, 7)):
        icon.line([(16, 11), tip], 1, ramp(LEAF))
    return icon


@item("potato_seeds")
def potato_seeds():
    # Seed potatoes: cut halves with pale sprouts growing from their eyes.
    icon = Icon()
    t = ramp("b8905a")
    for (x, y) in ((10, 19), (22, 19)):
        icon.ellipse((x - 7, y - 5, x + 7, y + 7), t)
        icon.ellipse((x - 5, y - 3, x + 5, y + 5), ramp("f0e0b0"))
        icon.line([(x, y - 4), (x + 1, y - 11)], 1, ramp("d8e8b8"))
        icon.dots([(x + 1, y - 12), (x + 2, y - 12)], (140, 200, 100))
    return icon


@item("pumpkin_seeds")
def pumpkin_seeds():
    # A little heap of flat cream pumpkin seeds on a leaf.
    icon = Icon()
    icon.ellipse((2, 16, 30, 30), ramp(LEAF))
    for (x, y) in ((10, 18), (15, 16), (20, 18), (12, 22), (18, 22), (24, 21), (15, 12), (8, 23)):
        icon.ellipse((x - 2, y - 3, x + 2, y + 3), ramp("f0e8cc"))
    return icon


@item("sunroot_seeds")
def sunroot_seeds():
    # Glowing golden seeds in a small wooden dish.
    icon = Icon()
    icon.ellipse((3, 16, 29, 29), ramp(WOOD))
    icon.ellipse((6, 16, 26, 24), ramp("6a4a2a"))
    for (x, y) in ((11, 19), (16, 18), (21, 19), (13, 21), (19, 21)):
        icon.ellipse((x - 2, y - 2, x + 2, y + 1), ramp("f8d040"))
    _float(icon, [(10, 12), (16, 9), (22, 12)], "ffe890")
    return icon


@item("frostberry_seeds")
def frostberry_seeds():
    # A small glass jar of pale blue seeds, frost creeping over the glass.
    icon = Icon()
    icon.rect((12, 4, 20, 7), ramp(WOOD))
    icon.rect((8, 7, 24, 28), ramp("d8eef4"))
    for (x, y) in ((12, 22), (16, 24), (20, 22), (14, 19), (18, 18), (11, 25), (21, 25)):
        icon.ellipse((x - 1, y - 1, x + 1, y + 1), ramp("8ac8f0"))
    icon.dots([(9, 9), (10, 10), (23, 9), (22, 11), (9, 26)], WHITE)
    return icon
