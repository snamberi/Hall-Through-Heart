"""Raw food: meats, fish, eggs, milk, cheese and berries, each drawn on its
own. Fish swim to the right."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import BONE, WOOD, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _eye(icon, x, y, ring=None):
    if ring:
        icon.dots([(x - 1, y), (x, y - 1), (x + 1, y), (x, y + 1)], _c(ring))
    icon.dots([(x, y)], (20, 16, 20))


# ================================================================ meats

@item("beef")
def beef():
    # A thick raw beef steak: deep red, white marbling, a rim of fat.
    icon = Icon()
    icon.poly([(4, 14), (8, 7), (17, 5), (26, 8), (29, 16), (25, 25), (14, 27), (6, 23)], ramp("f4d8d0"))
    icon.poly([(7, 14), (10, 9), (17, 8), (24, 10), (26, 16), (23, 22), (14, 24), (8, 21)], ramp("c83a44"))
    for pts in (((11, 12), (14, 14), (17, 13)), ((15, 18), (19, 17), (22, 19)), ((10, 18), (12, 20))):
        icon.dots(list(pts), (244, 200, 200))
    icon.dots([(12, 10), (13, 10)], (255, 150, 150))
    return icon


@item("pork")
def pork():
    # A pink pork chop with a curved bone along its edge.
    icon = Icon()
    icon.poly([(6, 10), (16, 5), (26, 9), (27, 19), (20, 26), (9, 24), (5, 17)], ramp("f0a8a0"))
    icon.poly([(6, 10), (16, 5), (18, 7), (8, 12)], ramp("f8e8e0"))
    icon.line([(18, 12), (24, 18)], 2, ramp(BONE))
    icon.ellipse((22, 17, 27, 22), ramp(BONE))
    icon.dots([(12, 15), (14, 18), (17, 20)], (230, 140, 140))
    return icon


@item("mutton")
def mutton():
    # A leg of mutton: a rosy rounded joint narrowing to a bare bone end.
    icon = Icon()
    icon.line([(20, 12), (27, 5)], 3, ramp(BONE))
    icon.ellipse((25, 2, 30, 7), ramp(BONE))
    icon.poly([(4, 20), (8, 11), (16, 8), (22, 12), (21, 20), (14, 28), (7, 27)], ramp("e08a84"))
    icon.poly([(8, 11), (16, 8), (22, 12), (17, 13), (9, 15)], ramp("f4dcd4"))
    icon.dots([(11, 19), (14, 22), (9, 23)], (200, 100, 100))
    return icon


@item("goat_meat")
def goat_meat():
    # A rack of goat ribs: dark red meat with pale bones fanning out.
    icon = Icon()
    for k in range(4):
        icon.line([(8 + k * 5, 18), (6 + k * 6, 5)], 2, ramp(BONE))
    icon.poly([(4, 16), (28, 14), (29, 24), (20, 28), (6, 27)], ramp("b04a44"))
    icon.line([(5, 17), (28, 15)], 1, ramp("f0d8cc"))
    icon.dots([(10, 21), (16, 23), (22, 20)], (150, 50, 50))
    return icon


@item("venison")
def venison():
    # A lean dark red venison loin, tied with string.
    icon = Icon()
    t = ramp("9a2a34")
    icon.poly([(3, 21), (6, 13), (15, 8), (26, 7), (29, 13), (24, 21), (12, 25)], t)
    for x in (10, 16, 22):
        icon.line([(x, 9 - (x - 10) // 6), (x - 2, 23 - (x - 10) // 4)], 1, ramp("e8dcc4"))
    icon.dots([(8, 15), (9, 14)], t[0])
    return icon


@item("bear_meat")
def bear_meat():
    # A huge dark slab of bear meat with a strip of shaggy fur still on.
    icon = Icon()
    icon.poly([(3, 12), (12, 5), (25, 5), (30, 13), (27, 26), (14, 29), (4, 24)], ramp("8a2a2e"))
    fur = icon.poly([(3, 12), (12, 5), (25, 5), (30, 13), (27, 11), (21, 9), (12, 9), (5, 14)], ramp("4a3020"))
    icon.scatter(fur, _c("6a4830"), 0.3, 2)
    icon.dots([(10, 18), (16, 20), (22, 16), (13, 24)], (200, 140, 140))
    return icon


@item("chicken_meat")
def chicken_meat():
    # A raw chicken drumstick: pale pink skin, a knob of bone.
    icon = Icon()
    icon.line([(18, 15), (26, 7)], 3, ramp(BONE))
    icon.ellipse((24, 3, 30, 9), ramp(BONE))
    icon.ellipse((4, 10, 21, 27), ramp("f4c0b0"))
    icon.dots([(8, 14), (10, 13), (7, 16)], (255, 230, 220))
    icon.dots([(11, 19), (14, 21), (16, 17)], (230, 160, 150))
    return icon


@item("pheasant_meat")
def pheasant_meat():
    # A small plucked pheasant: a pale pink round body, legs tied up.
    icon = Icon()
    icon.ellipse((4, 9, 25, 26), ramp("eab0a4"))
    icon.ellipse((20, 6, 28, 13), ramp("eab0a4"))
    for (x0, y0) in ((9, 24), (14, 25)):
        icon.line([(x0, y0), (x0 - 2, y0 + 5)], 2, ramp("e8c070"))
    icon.line([(6, 28), (14, 30)], 1, ramp("d8c8a0"))
    icon.dots([(9, 13), (10, 12), (14, 15), (18, 18)], (250, 220, 214))
    return icon


@item("hare_meat")
def hare_meat():
    # A hare's hind leg: a long pale haunch with the foot bone showing.
    icon = Icon()
    icon.line([(19, 19), (28, 28)], 2, ramp(BONE))
    icon.poly([(4, 10), (11, 5), (19, 8), (22, 17), (18, 22), (9, 20)], ramp("e8a8a0"))
    icon.dots([(9, 9), (10, 8)], (255, 220, 214))
    icon.dots([(13, 13), (16, 15)], (200, 120, 120))
    return icon


@item("lizard_meat")
def lizard_meat():
    # A cut length of lizard tail: pale meat in the cut end, scaly gold-green
    # skin round it.
    icon = Icon()
    t = ramp("8a9a40")
    icon.poly([(4, 18), (20, 8), (26, 10), (28, 15), (12, 26), (6, 24)], t)
    for k in range(4):
        icon.dots([(8 + k * 4, 18 - k * 2), (9 + k * 4, 19 - k * 2)], t[0])
    icon.ellipse((22, 8, 29, 16), ramp("f0c8b8"))
    icon.dots([(25, 11)], (220, 160, 150))
    return icon


@item("crab_meat")
def crab_meat():
    # A cracked red crab claw with white meat bulging from it.
    icon = Icon()
    icon.poly([(4, 24), (10, 14), (18, 10), (24, 14), (20, 22), (10, 28)], ramp("d0603a"))
    icon.poly([(18, 10), (22, 3), (25, 6), (24, 14)], ramp("d0603a"))
    icon.poly([(24, 14), (30, 8), (29, 14), (26, 17)], ramp("d0603a"))
    icon.ellipse((12, 14, 21, 22), ramp("f8f0ea"))
    icon.dots([(14, 17), (17, 19)], (240, 180, 160))
    return icon


# ================================================================== fish

@item("minnow")
def minnow():
    # A small silver minnow with a dark stripe down its side.
    icon = Icon()
    icon.poly([(5, 13), (9, 16), (5, 19)], ramp("8a9aa4"))
    icon.ellipse((8, 11, 26, 21), ramp("b8c8d0"))
    icon.line([(10, 16), (23, 16)], 1, ramp("5a6a74"))
    icon.dots([(11, 13), (14, 12), (17, 12)], WHITE)
    _eye(icon, 22, 15)
    return icon


@item("perch")
def perch():
    # A perch: green-gold with dark vertical bars, a spiny back fin and red
    # lower fins.
    icon = Icon()
    t = ramp("a0b850")
    icon.poly([(10, 11), (14, 4), (19, 4), (21, 10)], ramp("6a7a3a"))
    icon.poly([(2, 10), (7, 16), (2, 22)], ramp("c86040"))
    icon.ellipse((5, 9, 29, 24), t)
    for x in (10, 14, 18, 22):
        icon.line([(x, 11), (x - 1, 21)], 1, [ramp("4a6a2a")[2]] * 5)
    icon.poly([(13, 22), (17, 22), (14, 27)], ramp("c86040"))
    icon.dots([(9, 20), (12, 21), (15, 22)], (240, 230, 180))
    _eye(icon, 25, 14, "f0c040")
    return icon


@item("trout")
def trout():
    # A trout: silvery pink side with a rosy stripe, speckled with black.
    icon = Icon()
    t = ramp("d8b0a4")
    icon.poly([(2, 10), (7, 16), (2, 22)], t)
    icon.ellipse((5, 10, 29, 23), t)
    icon.line([(8, 17), (26, 16)], 2, ramp("e88a8a"))
    for (x, y) in ((10, 13), (13, 12), (16, 13), (19, 12), (22, 13), (12, 20), (17, 20), (21, 19)):
        icon.dots([(x, y)], (40, 36, 40))
    _eye(icon, 25, 14)
    return icon


@item("pike")
def pike():
    # A long pike: olive green with rows of pale spots, a flat toothy snout,
    # its fins set far back.
    icon = Icon()
    t = ramp("7a9a5a")
    icon.poly([(1, 11), (5, 16), (1, 21)], t)
    icon.poly([(5, 13), (24, 11), (31, 15), (24, 19), (5, 19)], t)
    icon.poly([(7, 13), (10, 8), (12, 13)], ramp("5a7a3a"))
    icon.poly([(7, 19), (10, 24), (12, 19)], ramp("5a7a3a"))
    for (x, y) in ((14, 13), (18, 13), (22, 13), (16, 16), (20, 16), (13, 17)):
        icon.dots([(x, y)], (210, 220, 150))
    icon.dots([(28, 16), (30, 16)], WHITE)
    _eye(icon, 25, 14, "e8d870")
    return icon


@item("salmon")
def salmon():
    # A salmon: a deep body, silver-pink with a darker back, a hooked jaw.
    icon = Icon()
    t = ramp("f09070")
    icon.poly([(2, 9), (7, 16), (2, 23)], ramp("c85a4a"))
    icon.ellipse((5, 8, 29, 25), t)
    icon.poly([(8, 10), (27, 11), (26, 13), (9, 13)], ramp("9a6a6a"))
    icon.dots([(11, 11), (15, 11), (19, 11), (23, 11)], (60, 40, 50))
    icon.dots([(8, 20), (12, 21), (16, 21)], (255, 220, 200))
    icon.dots([(28, 18), (27, 19)], ramp("c85a4a")[3])
    _eye(icon, 24, 15)
    return icon


@item("eel")
def eel():
    # An eel coiled in an S: long, dark olive, a pale belly, a little face.
    icon = Icon()
    t = ramp("5a6a4a")
    pts = []
    for i in range(30):
        a = i / 29
        pts.append((4 + a * 24, 16 + math.sin(a * math.tau) * 8))
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        icon.line([(x0, y0), (x1, y1)], 4, t)
    for (x, y) in pts[2:-3:3]:
        icon.dots([(round(x), round(y) + 1)], (180, 190, 140))
    _eye(icon, 27, 15)
    return icon


@item("catfish")
def catfish():
    # A whiskered catfish: brown, a wide flat head with long barbels.
    icon = Icon()
    t = ramp("8a7a5a")
    icon.poly([(2, 12), (7, 16), (2, 21)], t)
    icon.poly([(5, 13), (14, 9), (24, 10), (29, 14), (28, 19), (14, 22), (5, 19)], t)
    icon.dots([(10, 19), (14, 20), (18, 20)], (220, 210, 180))
    for (a, b) in (((28, 17), (31, 22)), ((27, 18), (29, 25)), ((28, 13), (31, 9))):
        icon.line([a, b], 1, ramp("4a3a24"))
    _eye(icon, 24, 13)
    return icon


@item("glowfin")
def glowfin():
    # A deep blue fish whose fins and side spots glow pale cyan.
    icon = Icon()
    icon.poly([(1, 8), (8, 16), (1, 24)], ramp("a0f0ff"))
    icon.poly([(12, 9), (17, 2), (21, 9)], ramp("a0f0ff"))
    icon.ellipse((5, 9, 28, 23), ramp("3a6ab0"))
    for (x, y) in ((11, 15), (15, 17), (19, 15), (13, 19)):
        icon.dots([(x, y)], (200, 255, 255))
    _eye(icon, 23, 14, "a0f0ff")
    for (x, y) in ((0, 6), (17, 0), (0, 26)):
        icon.put(x, y, (200, 250, 255), part=False)
        icon.no_outline.add((x, y))
    return icon


@item("golden_carp")
def golden_carp():
    # A golden carp: glowing gold scales in rows, long trailing fins.
    icon = Icon()
    t = ramp("f0c040")
    icon.poly([(1, 6), (9, 15), (2, 27), (6, 16)], ramp("f8d878"))
    icon.poly([(12, 9), (18, 3), (23, 9)], ramp("f8d878"))
    icon.ellipse((6, 8, 28, 24), t)
    for y in (12, 15, 18, 21):
        for x in range(10 + (y % 2) * 2, 24, 4):
            icon.dots([(x, y)], t[3])
    icon.dots([(28, 17), (29, 18)], (200, 120, 40))
    _eye(icon, 23, 14)
    icon.sparkle(26, 5)
    return icon


# ============================================================= farm etc.

@item("egg")
def egg():
    # A single brown hen's egg with a soft highlight.
    icon = Icon()
    icon.ellipse((9, 5, 23, 27), ramp("e8c8a0"))
    icon.dots([(12, 9), (12, 10), (13, 8)], WHITE)
    icon.dots([(17, 20), (14, 22)], ramp("e8c8a0")[3])
    return icon


@item("milk")
def milk():
    # A stoneware jug of milk, white spilling at the lip, a handle.
    icon = Icon()
    t = ramp("8aa0b8")
    icon.ring((19, 11, 28, 22), 2, t)
    icon.poly([(9, 8), (21, 8), (24, 26), (6, 26)], t)
    icon.poly([(8, 6), (22, 6), (21, 9), (9, 9)], ramp("f4f4f0"))
    icon.poly([(7, 5), (10, 3), (11, 7)], ramp("f4f4f0"))
    icon.rect((7, 15, 23, 17), ramp("4a6a8a"))
    return icon


@item("cheese")
def cheese():
    # A wedge of yellow cheese with holes, its rind darker.
    icon = Icon()
    icon.poly([(3, 22), (25, 10), (29, 14), (29, 25), (3, 26)], ramp("f0c850"))
    icon.poly([(3, 22), (25, 10), (29, 14), (8, 23)], ramp("f8e090"))
    for (x, y, r) in ((12, 23, 1), (20, 21, 2), (25, 19, 1), (17, 17, 1)):
        icon.ellipse((x - r, y - r, x + r, y + r), [_c("c89830")] * 5, flat=True, rim=False)
    return icon


@item("wild_berries")
def wild_berries():
    # A sprig of red wild berries with two leaves.
    icon = Icon()
    icon.line([(16, 3), (14, 12)], 1, ramp("5a7a3a"))
    icon.poly([(16, 5), (24, 2), (21, 9)], ramp("5aa040"))
    icon.poly([(15, 7), (7, 4), (10, 11)], ramp("5aa040"))
    for (x, y) in ((10, 16), (17, 15), (13, 21), (21, 21), (8, 23), (17, 26)):
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), ramp("d8404a"))
        icon.dots([(x - 1, y - 1)], (255, 200, 200))
    return icon


@item("thornberries")
def thornberries():
    # A thorny twig with dark purple berries clustered on it.
    icon = Icon()
    t = ramp("6a4a3a")
    icon.line([(4, 27), (27, 6)], 2, t)
    for (x, y) in ((9, 21), (16, 14), (22, 9)):
        icon.dots([(x - 1, y - 2), (x + 2, y + 1)], (230, 220, 200))
    for (x, y) in ((11, 15), (15, 19), (19, 12), (22, 17), (13, 24)):
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), ramp("6a2a6a"))
        icon.dots([(x - 1, y - 1)], (220, 170, 220))
    return icon


@item("frostberry")
def frostberry():
    # Pale blue frostberries rimed with frost on a silver stem.
    icon = Icon()
    icon.line([(16, 3), (16, 12)], 1, ramp("a8b8c8"))
    for (x, y) in ((11, 15), (21, 15), (16, 20), (10, 23), (22, 23)):
        icon.ellipse((x - 4, y - 4, x + 4, y + 4), ramp("8ac8f0"))
        icon.dots([(x - 2, y - 2), (x + 1, y - 3)], WHITE)
    return icon
