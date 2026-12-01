"""What creatures leave behind (hides, feathers, horns, shells, goo) and the
strange things of magic (shards, essence, dust), each drawn on its own."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import BONE, GOLD, SILVER, HEART, HEART_DARK, VOID, LEATHER, DARK_LEATHER, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _glow(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


def _hide(icon, colour, top=4, bottom=28, left=6, right=26, neck=3):
    """A skin pegged out flat: a body, four leg flaps, a neck flap at the
    top and a tail flap at the bottom."""
    mx = (left + right) // 2
    pts = [(mx - neck, top), (mx + neck, top), (mx + neck + 1, top + 4), (right + 3, top + 2), (right + 4, top + 6), (right, top + 9),
           (right, bottom - 9), (right + 4, bottom - 6), (right + 3, bottom - 2), (mx + 4, bottom - 3), (mx + 1, bottom + 1), (mx - 1, bottom + 1),
           (mx - 4, bottom - 3), (left - 3, bottom - 2), (left - 4, bottom - 6), (left, bottom - 9), (left, top + 9), (left - 4, top + 6),
           (left - 3, top + 2), (mx - neck - 1, top + 4)]
    return icon.poly(pts, ramp(colour))


# ================================================================ hides

@item("leather")
def leather():
    # A tanned leather sheet rolled at one end and tied with a thong.
    icon = Icon()
    t = ramp(LEATHER)
    icon.poly([(4, 8), (24, 5), (26, 24), (6, 27)], t)
    icon.ellipse((21, 4, 29, 26), t)
    icon.line([(25, 5), (25, 25)], 1, [t[3]] * 5)
    icon.rect((21, 14, 29, 15), ramp(DARK_LEATHER))
    icon.dots([(7, 10), (10, 9), (13, 9), (16, 8), (19, 8)], t[0])
    icon.dots([(6, 25), (9, 25), (12, 24), (15, 24), (18, 24)], t[3])
    return icon


@item("wool")
def wool():
    # A fluffy bundle of cream fleece in curly lumps.
    icon = Icon()
    t = ramp("eee6d6")
    for (x, y, r) in ((11, 18, 7), (21, 18, 7), (16, 11, 7), (9, 11, 5), (23, 11, 5), (16, 22, 6)):
        icon.ellipse((x - r, y - r, x + r, y + r), t)
    for (x, y) in ((9, 14), (14, 9), (20, 10), (23, 16), (12, 21), (18, 20), (16, 15)):
        icon.dots([(x, y), (x + 1, y + 1)], t[3])
        icon.dots([(x - 1, y - 1)], WHITE)
    return icon


@item("cow_hide")
def cow_hide():
    # A big cowhide: white with black patches.
    icon = Icon()
    p = _hide(icon, "ece6dc", 3, 28, 6, 26, 3)
    blk = [_c("2a2626")] * 5
    for box in ((8, 8, 14, 13), (17, 14, 25, 21), (9, 19, 13, 24), (18, 6, 22, 9)):
        icon.ellipse(box, blk, flat=True, rim=False)
    return icon


@item("pig_hide")
def pig_hide():
    # A pinkish pigskin, small and bristly, its edges curling.
    icon = Icon()
    t = ramp("e8a8a0")
    p = _hide(icon, "e8a8a0", 6, 26, 8, 24, 2)
    icon.scatter(p, t[3], 0.12, 3)
    icon.dots([(12, 10), (14, 9), (19, 12), (11, 17), (20, 20)], t[0])
    return icon


@item("deer_hide")
def deer_hide():
    # A tawny deer hide with a row of pale spots down each side.
    icon = Icon()
    t = ramp("c08a54")
    _hide(icon, "c08a54", 3, 28, 8, 24, 2)
    icon.line([(16, 5), (16, 26)], 1, [t[3]] * 5)
    for y in range(9, 24, 3):
        icon.dots([(12, y), (20, y + 1)], (244, 228, 200))
    return icon


@item("hare_pelt")
def hare_pelt():
    # A small soft grey-brown hare pelt with two long ears.
    icon = Icon()
    t = ramp("a8988a")
    icon.poly([(12, 9), (10, 1), (13, 2), (15, 9)], t)
    icon.poly([(17, 9), (19, 2), (22, 1), (20, 9)], t)
    _hide(icon, "a8988a", 8, 27, 10, 22, 3)
    icon.ellipse((14, 25, 18, 29), ramp("f4f0ea"))
    icon.dots([(11, 3), (20, 3)], (240, 200, 200))
    return icon


@item("fox_pelt")
def fox_pelt():
    # A fox pelt: orange fur with a white throat and a long bushy tail
    # tipped white.
    icon = Icon()
    t = ramp("e07a30")
    _hide(icon, "e07a30", 2, 22, 9, 23, 3)
    icon.poly([(13, 4), (19, 4), (16, 11)], ramp("f4ece0"))
    icon.poly([(14, 21), (18, 21), (22, 26), (20, 30), (14, 29)], t)
    icon.ellipse((14, 26, 21, 31), ramp("f4ece0"))
    icon.dots([(16, 13), (16, 16), (16, 19)], t[3])
    return icon


@item("hound_pelt")
def hound_pelt():
    # A grey hound pelt with a dark stripe down the back and a ragged edge.
    icon = Icon()
    t = ramp("8a8a92")
    p = _hide(icon, "8a8a92", 3, 28, 7, 25, 3)
    icon.rect((14, 4, 18, 27), [t[4]] * 5, flat=True, rim=False)
    icon.scatter(p, t[1], 0.12, 4)
    for (x, y) in ((4, 12), (28, 12), (4, 20), (28, 20)):
        icon.colour.pop((x, y), None)
    return icon


@item("bear_pelt")
def bear_pelt():
    # A huge dark bear pelt with shaggy fur and the paws' claws still on.
    icon = Icon()
    t = ramp("5a3e2a")
    p = _hide(icon, "5a3e2a", 2, 29, 6, 26, 4)
    icon.scatter(p, t[1], 0.15, 5)
    icon.scatter(p, t[4], 0.1, 6)
    for (x, y) in ((2, 7), (29, 7), (2, 26), (29, 26)):
        icon.dots([(x, y), (x + (1 if x < 16 else -1), y + 1)], _c(BONE))
    return icon


@item("frost_pelt")
def frost_pelt():
    # A white-blue pelt of a frost beast, its fur tipped with ice crystals.
    icon = Icon()
    t = ramp("d8e8f4")
    p = _hide(icon, "d8e8f4", 3, 28, 7, 25, 3)
    icon.scatter(p, _c("a8c8e8"), 0.15, 7)
    for (x, y) in ((10, 9), (21, 11), (13, 18), (20, 22), (16, 13)):
        icon.dots([(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)], WHITE)
    return icon


@item("troll_hide")
def troll_hide():
    # A thick green-grey troll hide, leathery and warty, with a seam of
    # coarse black hair.
    icon = Icon()
    t = ramp("7a8a6a")
    _hide(icon, "7a8a6a", 3, 28, 6, 26, 4)
    for (x, y) in ((10, 9), (21, 10), (12, 16), (20, 18), (11, 23), (22, 24), (16, 12)):
        icon.dots([(x, y)], t[0])
        icon.dots([(x + 1, y + 1)], t[4])
    icon.dots([(16, y) for y in range(6, 26, 2)], (30, 32, 28))
    return icon


# ============================================================== feathers

@item("feather")
def feather():
    # A plain white goose feather on the diagonal, its quill showing.
    icon = Icon()
    t = ramp("f0ece4")
    icon.poly([(26, 3), (29, 6), (18, 18), (10, 22), (14, 14)], t)
    icon.line([(6, 27), (27, 5)], 1, ramp("c8b89a"))
    icon.dots([(20, 9), (22, 11), (16, 14), (18, 16)], t[3])
    return icon


@item("pheasant_feather")
def pheasant_feather():
    # A long pheasant tail feather: barred bronze and black, a copper tip.
    icon = Icon()
    t = ramp("b8803a")
    icon.poly([(28, 2), (30, 4), (10, 25), (7, 27), (8, 23)], t)
    icon.line([(5, 29), (29, 3)], 1, ramp("6a4a2a"))
    for k in range(4, 24, 4):
        icon.dots([(9 + k - 1, 23 - k), (10 + k - 1, 23 - k), (9 + k, 22 - k)], (40, 28, 20))
    icon.dots([(27, 3), (28, 4), (26, 4)], (230, 140, 80))
    return icon


@item("harpy_feather")
def harpy_feather():
    # A storm harpy's slate-blue feather, white-edged, crackling at the tip.
    icon = Icon()
    t = ramp("607aa4")
    icon.poly([(26, 2), (30, 6), (16, 20), (8, 24), (12, 16)], t)
    icon.line([(5, 28), (27, 4)], 1, ramp("d8e0ec"))
    icon.dots([(27, 3), (29, 5), (25, 3), (29, 7)], WHITE)
    _glow(icon, [(30, 1), (31, 2), (29, 0)], "d0f0ff")
    return icon


# ============================================================ bones etc.

@item("bone")
def bone():
    # A long bone with knobbed ends, lying on the diagonal.
    icon = Icon()
    t = ramp(BONE)
    icon.line([(8, 24), (24, 8)], 4, t)
    for (x, y) in ((5, 23), (8, 27), (23, 5), (27, 8)):
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), t)
    icon.dots([(11, 19), (14, 16), (17, 13)], t[0])
    return icon


@item("claw")
def claw():
    # Three hooked black-tipped claws bound together at the root.
    icon = Icon()
    t = ramp("d8d0c0")
    for dx in (-7, 0, 7):
        icon.poly([(13 + dx, 26), (19 + dx, 26), (19 + dx, 15), (16 + dx, 5), (15 + dx + 2, 12)], t)
        icon.dots([(16 + dx, 5), (16 + dx, 6), (17 + dx, 7)], (40, 34, 30))
    icon.rect((5, 23, 27, 27), ramp(LEATHER))
    return icon


@item("antler")
def antler():
    # A branching stag antler of pale bone, three tines.
    icon = Icon()
    t = ramp("d8c8a8")
    icon.line([(8, 28), (12, 18), (14, 10), (20, 3)], 3, t)
    icon.line([(12, 18), (20, 15), (25, 10)], 2, t)
    icon.line([(14, 10), (9, 5)], 2, t)
    icon.line([(20, 15), (24, 18)], 2, t)
    icon.ellipse((5, 25, 11, 30), ramp("a89070"))
    return icon


@item("boar_tusk")
def boar_tusk():
    # A curved ivory tusk, yellowed at the root, sharp at the tip.
    icon = Icon()
    t = ramp("f0e6c8")
    pts = []
    for i in range(12):
        a = math.radians(200 + i * 13)
        pts.append((16 + math.cos(a) * 12, 18 + math.sin(a) * 12))
    for i in range(11, -1, -1):
        a = math.radians(200 + i * 13)
        r = 12 - 6 * (1 - i / 11) ** 0.7
        pts.append((16 + math.cos(a) * r, 18 + math.sin(a) * r))
    icon.poly(pts, t)
    icon.dots([(6, 15), (7, 16), (6, 17)], (200, 170, 110))
    return icon


@item("goat_horn")
def goat_horn():
    # A ridged goat horn curving back on itself, grey-brown.
    icon = Icon()
    t = ramp("9a8a74")
    icon.line([(8, 27), (9, 20), (12, 13), (17, 8), (23, 7), (26, 11), (24, 15)], 6, t)
    for (x, y) in ((9, 22), (10, 18), (12, 14), (15, 10), (19, 8)):
        icon.dots([(x, y), (x + 1, y)], t[4])
    return icon


@item("fiend_horn")
def fiend_horn():
    # A black fiend horn with a red glowing groove, spiralling to a point.
    icon = Icon()
    t = ramp("3a2a2a")
    icon.poly([(8, 29), (14, 28), (17, 20), (22, 12), (27, 3), (20, 8), (13, 17)], t)
    icon.dots([(11, 26), (13, 22), (15, 19), (18, 15), (21, 11), (24, 7)], _c("ff5a4a"))
    _glow(icon, [(28, 2), (29, 1)], "ff8a6a")
    return icon


@item("chitin")
def chitin():
    # A curved plate of dark green-black chitin with a glossy highlight.
    icon = Icon()
    t = ramp("3a4a3a")
    icon.poly([(4, 18), (9, 8), (18, 4), (26, 7), (28, 16), (22, 24), (12, 27)], t)
    for (a, b) in (((8, 12), (24, 9)), ((7, 18), (26, 16))):
        icon.line([a, b], 1, [t[4]] * 5)
    icon.dots([(11, 9), (12, 9), (13, 8), (10, 10)], (180, 210, 170))
    return icon


@item("crab_shell")
def crab_shell():
    # An empty red crab shell, wide and bumpy, with the stubs of its legs.
    icon = Icon()
    t = ramp("d0603a")
    for s in (-1, 1):
        for k in range(3):
            icon.line([(16 + s * 9, 16 + k * 3), (16 + s * 14, 19 + k * 3)], 2, ramp("b04a2a"))
    icon.ellipse((5, 7, 27, 25), t)
    for (x, y) in ((11, 12), (16, 10), (21, 12), (13, 17), (19, 17)):
        icon.dots([(x, y)], t[0])
    icon.dots([(12, 8), (20, 8)], (30, 20, 20))
    return icon


@item("lizard_scale")
def lizard_scale():
    # Three overlapping sunscale plates, gold-green with a bright edge.
    icon = Icon()
    for (x, y) in ((12, 18), (20, 14), (14, 9)):
        icon.poly([(x - 6, y), (x, y - 6), (x + 6, y), (x, y + 8)], ramp("a8b040"))
        icon.dots([(x - 3, y - 2), (x - 2, y - 3)], (240, 240, 160))
    return icon


@item("spider_silk")
def spider_silk():
    # A spool-like skein of silk wound round itself, a loose thread trailing.
    icon = Icon()
    t = ramp("e8e8f0")
    icon.ellipse((6, 8, 26, 26), t)
    for r in (3, 6, 9):
        icon.ring((16 - r, 17 - r, 16 + r, 17 + r), 1, [t[3]] * 5)
    for (x, y) in ((25, 8), (27, 6), (28, 4), (29, 2)):
        icon.put(x, y, t[1], part=False)
    return icon


@item("venom_sac")
def venom_sac():
    # A swollen purple sac with green venom sloshing inside and a dripping
    # duct.
    icon = Icon()
    icon.ellipse((6, 5, 26, 25), ramp("8a4ab0"))
    icon.ellipse((10, 13, 22, 23), ramp("8ad050"))
    icon.poly([(14, 24), (18, 24), (16, 28)], ramp("8a4ab0"))
    icon.ellipse((15, 28, 17, 31), ramp("8ad050"))
    icon.dots([(11, 9), (12, 8)], WHITE)
    return icon


@item("slime_gel")
def slime_gel():
    # A wobbling blob of lime green gel with a bubble inside.
    icon = Icon()
    icon.poly([(4, 26), (6, 17), (11, 10), (17, 7), (23, 10), (27, 18), (28, 26)], ramp("a8e070"))
    icon.ellipse((15, 15, 20, 20), ramp("d8ffb0"))
    icon.dots([(10, 14), (11, 13), (12, 12)], WHITE)
    return icon


@item("toad_slime")
def toad_slime():
    # A little clay pot of olive toad slime with a drip down its side.
    icon = Icon()
    icon.poly([(8, 12), (24, 12), (26, 27), (6, 27)], ramp("a87a50"))
    icon.ellipse((7, 9, 25, 15), ramp("98b050"))
    icon.poly([(20, 13), (23, 13), (22, 20)], ramp("98b050"))
    icon.dots([(11, 11), (12, 10)], (230, 240, 180))
    return icon


@item("husk_fragment")
def husk_fragment():
    # A dry grey-brown piece of a shed husk, papery and split.
    icon = Icon()
    t = ramp("a89a80")
    icon.poly([(5, 20), (9, 8), (18, 4), (26, 9), (24, 19), (17, 22), (14, 28), (10, 23)], t)
    icon.line([(10, 10), (14, 24)], 1, [t[4]] * 5)
    for y in range(9, 20, 3):
        icon.line([(12, y), (24, y - 1)], 1, [t[3]] * 5)
    return icon


@item("bat_wing")
def bat_wing():
    # A bat's leathery wing spread: bony fingers with dark membrane
    # scalloped between them.
    icon = Icon()
    icon.poly([(4, 8), (28, 6), (26, 14), (22, 12), (19, 19), (15, 15), (11, 23), (8, 17), (4, 20)], ramp("4a3a4a"))
    for (x, y) in ((28, 6), (22, 12), (15, 15), (8, 17)):
        icon.line([(4, 8), (x, y)], 1, ramp("8a7a8a"))
    icon.dots([(28, 5), (29, 5)], (210, 200, 190))
    return icon


@item("lurker_tongue")
def lurker_tongue():
    # A long pink-grey lurker tongue, forked at the end, coiled once.
    icon = Icon()
    t = ramp("c07a80")
    icon.ring((4, 10, 18, 24), 4, t)
    icon.line([(16, 12), (24, 8)], 4, t)
    icon.line([(24, 8), (29, 4)], 2, t)
    icon.line([(24, 8), (29, 9)], 2, t)
    icon.dots([(7, 15), (9, 13)], t[0])
    return icon


@item("scorpion_stinger")
def scorpion_stinger():
    # A scorpion's tail tip: a swollen amber bulb and a black hooked sting
    # with a bead of venom.
    icon = Icon()
    icon.ellipse((5, 11, 21, 25), ramp("c89040"))
    icon.poly([(17, 13), (25, 6), (28, 4), (26, 9), (20, 18)], ramp("2a2020"))
    icon.ellipse((27, 2, 30, 5), ramp("8ad050"))
    icon.rect((4, 21, 10, 25), ramp("a87030"))
    icon.dots([(9, 14), (10, 13)], (255, 230, 180))
    return icon


@item("mummy_wrap")
def mummy_wrap():
    # A roll of old yellowed linen bandage, a loose end hanging, stained.
    icon = Icon()
    t = ramp("e0d4b4")
    icon.ellipse((4, 6, 22, 24), t)
    icon.ring((8, 10, 18, 20), 1, [t[3]] * 5)
    icon.ring((11, 13, 15, 17), 1, [t[3]] * 5)
    icon.poly([(18, 18), (28, 22), (27, 29), (22, 28), (16, 22)], t)
    icon.dots([(24, 25), (25, 24), (10, 8)], (160, 140, 100))
    return icon


@item("wraith_cloth")
def wraith_cloth():
    # A tattered scrap of pale ghostly cloth, its ragged end fading away.
    icon = Icon()
    t = ramp("dfe6ee")
    icon.poly([(4, 6), (24, 4), (27, 12), (24, 18), (26, 24), (21, 22), (18, 28), (15, 23), (11, 27), (8, 21), (4, 24)], t)
    icon.dots([(9, 10), (14, 9), (19, 12)], t[3])
    _glow(icon, [(28, 26), (20, 30), (12, 30), (3, 27)], "c8d8f0")
    return icon


@item("crimson_plate")
def crimson_plate():
    # A shard of a Heartsworn Knight's armour: crimson plate broken jagged,
    # a gold trim along one edge, a red light still in its rivet.
    icon = Icon()
    t = ramp("c8404e")
    icon.poly([(4, 10), (24, 5), (28, 12), (22, 17), (25, 22), (17, 27), (13, 22), (6, 25)], t)
    icon.line([(4, 10), (24, 5)], 1, ramp(GOLD))
    icon.ellipse((14, 12, 18, 16), ramp("ff5a6a"))
    icon.dots([(15, 13)], WHITE)
    return icon


# ======================================================== magic things

@item("stone_heart")
def stone_heart():
    # A golem's heart: a heart shape carved from grey stone, a dim amber
    # light in a crack.
    icon = Icon()
    t = ramp("8a8794")
    icon.ellipse((4, 5, 17, 18), t)
    icon.ellipse((15, 5, 28, 18), t)
    icon.poly([(4, 12), (28, 12), (16, 28)], t)
    icon.dots([(15, 9), (16, 12), (15, 15), (17, 18), (16, 21)], _c("ffc860"))
    icon.dots([(8, 8), (9, 8)], t[0])
    return icon


@item("heartstone")
def heartstone():
    # Raw heartstone: a rough red crystal shaped like a heart, glowing.
    icon = Icon()
    t = ramp(HEART)
    icon.poly([(16, 9), (11, 4), (5, 6), (4, 13), (16, 28), (28, 13), (27, 6), (21, 4)], t)
    icon.poly([(11, 4), (5, 6), (8, 12), (16, 9)], [mix(_c(HEART), (255, 255, 255), 0.35)] * 5, flat=True, rim=False)
    icon.line([(16, 9), (16, 26)], 1, [t[3]] * 5)
    icon.dots([(8, 7), (9, 7)], WHITE)
    _glow(icon, [(2, 10), (30, 10), (16, 31)], "ff8a9a")
    return icon


@item("heart_shard")
def heart_shard():
    # A splinter of something vast: a sliver of glowing pink crystal.
    icon = Icon()
    icon.poly([(8, 27), (12, 14), (21, 3), (19, 15), (13, 25)], ramp("ff6a7a"))
    icon.line([(12, 22), (19, 7)], 1, ramp("ffd0d8"))
    icon.sparkle(23, 5, (255, 200, 210))
    _glow(icon, [(6, 26), (15, 28)], "ff8a9a")
    return icon


@item("rift_shard")
def rift_shard():
    # A shard from a rift gate: a cracked black-blue crystal with a blue
    # tear of light running through it.
    icon = Icon()
    icon.poly([(6, 24), (10, 8), (17, 3), (25, 9), (26, 22), (16, 29)], ramp("2a3a5a"))
    icon.dots([(16, 5), (15, 9), (17, 13), (14, 17), (16, 21), (15, 25)], _c("8ad0ff"))
    icon.dots([(16, 13), (15, 14)], WHITE)
    _glow(icon, [(16, 1), (16, 31), (3, 16), (29, 16)], "8ad0ff")
    return icon


@item("void_shard")
def void_shard():
    # A jagged violet shard of nothing, edges hazy, a star inside.
    icon = Icon()
    icon.poly([(7, 25), (11, 9), (20, 4), (17, 13), (25, 11), (16, 28)], ramp("6a42b0"))
    icon.dots([(15, 16)], WHITE)
    icon.dots([(12, 12), (13, 11)], (210, 190, 255))
    _glow(icon, [(5, 27), (22, 3), (27, 10), (18, 29)], "b090ff")
    return icon


@item("void_crystal")
def void_crystal():
    # A cluster of deep violet void crystals on a black base, glowing.
    icon = Icon()
    t = ramp("7a52c0")
    icon.ellipse((4, 22, 28, 30), ramp("2a2038"))
    for (x0, h, w) in ((10, 14, 3), (16, 20, 4), (22, 12, 3)):
        icon.poly([(x0 - w, 26), (x0 - w, 26 - h + w), (x0, 26 - h), (x0 + w, 26 - h + w), (x0 + w, 26)], t)
        icon.line([(x0 - 1, 26 - h + 2), (x0 - 1, 25)], 1, [t[0]] * 5)
    _glow(icon, [(16, 3), (6, 10), (26, 11)], "c0a0ff")
    return icon


@item("cultist_sigil")
def cultist_sigil():
    # A cultist's sigil: a bone disc carved with an eye inside a broken
    # circle, hung from a black cord.
    icon = Icon()
    icon.line([(10, 2), (16, 7), (22, 2)], 1, ramp("2a2030"))
    t = ramp("d8ccb4")
    icon.ellipse((5, 7, 27, 29), t)
    icon.ring((8, 10, 24, 26), 1, ramp("6a3a8a"))
    icon.ellipse((11, 15, 21, 21), ramp("c08cff"))
    icon.ellipse((14, 16, 18, 20), ramp("2a1040"))
    for p in ((8, 18), (9, 18), (23, 18), (24, 18)):
        icon.colour[p] = t[2]
    return icon


@item("boss_trophy")
def boss_trophy():
    # A gold cup on a stepped base, two handles, a red stone, for proof that
    # something great fell.
    icon = Icon()
    g = ramp(GOLD)
    icon.ring((3, 7, 11, 17), 2, g)
    icon.ring((21, 7, 29, 17), 2, g)
    icon.poly([(7, 4), (25, 4), (23, 14), (18, 19), (14, 19), (9, 14)], g)
    icon.rect((14, 19, 18, 23), g)
    icon.rect((9, 23, 23, 26), ramp("8a5a34"))
    icon.rect((7, 26, 25, 29), ramp("6a4224"))
    icon.ellipse((14, 8, 18, 12), ramp("ff5a5a"))
    icon.dots([(10, 6), (11, 7)], (255, 250, 220))
    return icon


@item("essence")
def essence():
    # A bead of what keeps the dead moving: a pale green-white flame in a
    # tiny stoppered phial.
    icon = Icon()
    icon.rect((13, 3, 19, 6), ramp("8a6a4a"))
    icon.poly([(12, 7), (20, 7), (22, 12), (24, 20), (21, 27), (11, 27), (8, 20), (10, 12)], ramp("d8eef4"))
    icon.poly([(16, 11), (20, 18), (19, 24), (13, 24), (12, 18)], ramp("a8ffd0"))
    icon.ellipse((14, 18, 18, 23), ramp("f0fff8"))
    icon.dots([(11, 12), (10, 15)], WHITE)
    return icon


@item("enchanted_dust")
def enchanted_dust():
    # A small heap of shimmering silver-violet dust, sparkles rising.
    icon = Icon()
    t = ramp("c8c0e8")
    p = icon.poly([(4, 27), (10, 20), (16, 15), (22, 20), (28, 27)], t)
    icon.scatter(p, WHITE, 0.15, 3)
    icon.scatter(p, _c("a890e0"), 0.15, 4)
    icon.sparkle(16, 9, (240, 230, 255))
    icon.sparkle(7, 13, (220, 220, 255))
    icon.sparkle(25, 12, (255, 240, 255))
    return icon
