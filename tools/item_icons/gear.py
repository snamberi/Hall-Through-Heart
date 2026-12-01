"""Mount and pet gear, trinkets, keys, tokens and the last odds and ends,
each drawn on its own."""
import math

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import (STEEL, IRON, DARK_IRON, GOLD, SILVER, BONE, HEART, HEART_DARK, LEATHER, DARK_LEATHER, WOOD, DARK_WOOD,
                     PALE_WOOD, CLOTH_RED, CLOTH_BLUE, NAVY, WHITE)


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _glow(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


# ================================================================ whistles

@item("pony_whistle")
def pony_whistle():
    # A short wooden whistle on a cord, a little horseshoe charm on it.
    icon = Icon()
    icon.line([(4, 4), (10, 12)], 1, ramp("c8a870"))
    icon.poly([(9, 12), (14, 10), (28, 24), (24, 28)], ramp(PALE_WOOD))
    icon.ellipse((19, 19, 23, 23), ramp("3a2418"))
    icon.ring((2, 14, 10, 22), 2, ramp(IRON))
    icon.rect((2, 18, 10, 22), [(0, 0, 0)] * 5)
    for p in [p for p, c in icon.colour.items() if c == (0, 0, 0)]:
        del icon.colour[p]
        icon.part.pop(p, None)
    return icon


@item("horse_whistle")
def horse_whistle():
    # A brass whistle on a leather strap, a horse head stamped on it.
    icon = Icon()
    icon.line([(3, 3), (10, 10)], 2, ramp(LEATHER))
    icon.poly([(8, 11), (13, 7), (29, 23), (24, 28)], ramp(GOLD))
    icon.ellipse((22, 21, 26, 25), ramp("5a4020"))
    icon.dots([(15, 13), (16, 12), (17, 13), (16, 15), (17, 16)], (150, 100, 40))
    return icon


@item("sand_strider_whistle")
def sand_strider_whistle():
    # A whistle of sun-bleached bone wrapped in a blue desert cloth.
    icon = Icon()
    icon.poly([(6, 9), (10, 5), (28, 23), (24, 27)], ramp(BONE))
    icon.ellipse((22, 20, 26, 24), ramp("6a5a40"))
    icon.poly([(10, 11), (14, 7), (19, 12), (15, 16)], ramp("4a8ac8"))
    icon.line([(12, 15), (9, 25)], 1, ramp("4a8ac8"))
    return icon


@item("frost_elk_whistle")
def frost_elk_whistle():
    # A curved elk horn bound with silver, frost on its tip.
    icon = Icon()
    t = ramp("e0d8c8")
    icon.line([(4, 27), (10, 18), (17, 11), (25, 6), (28, 4)], 5, t)
    for x in (10, 15):
        icon.line([(x - 2, 23 - (x - 10)), (x + 2, 19 - (x - 10))], 1, ramp(SILVER))
    icon.dots([(27, 4), (28, 3), (26, 5)], WHITE)
    _glow(icon, [(30, 2), (30, 6)], "c8e8ff")
    return icon


@item("nightmare_whistle")
def nightmare_whistle():
    # A black iron bell with a burning violet clapper, smoke curling off.
    icon = Icon()
    t = ramp("2a2430")
    icon.ring((13, 1, 19, 7), 1, t)
    icon.poly([(16, 5), (22, 9), (24, 21), (27, 25), (5, 25), (8, 21), (10, 9)], t)
    icon.ellipse((13, 24, 19, 30), ramp("a050e0"))
    icon.dots([(11, 12), (11, 15)], (90, 80, 110))
    _glow(icon, [(16, 31), (9, 29), (23, 29), (4, 18), (28, 18)], "c080ff")
    return icon


# =========================================================== pet gear

@item("leather_collar")
def leather_collar():
    # A plain leather pet collar with a brass buckle and a round tag.
    icon = Icon()
    icon.ring((4, 6, 28, 26), 4, ramp(LEATHER))
    icon.rect((13, 22, 19, 28), ramp(GOLD))
    icon.rect((15, 24, 17, 26), ramp(LEATHER))
    icon.ellipse((22, 22, 28, 28), ramp(SILVER))
    return icon


@item("silver_collar")
def silver_collar():
    # A slim silver chain collar with a blue gem pendant.
    icon = Icon()
    for a in range(0, 360, 20):
        x = round(16 + math.cos(math.radians(a)) * 11)
        y = round(15 + math.sin(math.radians(a)) * 10)
        icon.ellipse((x - 1, y - 1, x + 1, y + 1), ramp(SILVER))
    icon.poly([(16, 24), (20, 27), (16, 31), (12, 27)], ramp("4a8af0"))
    icon.dots([(15, 26)], WHITE)
    return icon


@item("spiked_collar")
def spiked_collar():
    # A thick black collar studded with steel spikes all round.
    icon = Icon()
    icon.ring((5, 7, 27, 27), 4, ramp("3a2a2a"))
    for a in range(0, 360, 40):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = 16 + ca * 13, 17 + sa * 12
        icon.poly([(x - sa * 1.5, y + ca * 1.5), (16 + ca * 17, 17 + sa * 16), (x + sa * 1.5, y - ca * 1.5)], ramp(STEEL))
    return icon


@item("lucky_charm")
def lucky_charm():
    # A four-leaf clover pressed in a little glass charm on a ring.
    icon = Icon()
    icon.ring((13, 1, 19, 7), 1, ramp(SILVER))
    icon.ellipse((6, 6, 26, 28), ramp("d8eef4"))
    for (x, y) in ((13, 14), (19, 14), (13, 20), (19, 20)):
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), ramp("5ab050"))
    icon.line([(16, 17), (19, 25)], 1, ramp("3a7a30"))
    icon.dots([(9, 10), (9, 11)], WHITE)
    return icon


@item("swift_charm")
def swift_charm():
    # A little silver wing on a ring, light blue enamel on its feathers.
    icon = Icon()
    icon.ring((2, 2, 8, 8), 1, ramp(SILVER))
    icon.poly([(6, 8), (28, 6), (26, 12), (22, 11), (21, 17), (16, 16), (14, 22), (8, 18)], ramp(SILVER))
    for (a, b) in (((10, 10), (26, 8)), ((10, 13), (22, 13)), ((10, 16), (17, 18))):
        icon.line([a, b], 1, ramp("9ad0f0"))
    return icon


@item("heart_charm")
def heart_charm():
    # A small red enamel heart in a gold frame on a ring.
    icon = Icon()
    icon.ring((13, 0, 19, 6), 1, ramp(GOLD))
    icon.ellipse((4, 6, 17, 19), ramp(GOLD))
    icon.ellipse((15, 6, 28, 19), ramp(GOLD))
    icon.poly([(4, 13), (28, 13), (16, 29)], ramp(GOLD))
    icon.ellipse((7, 9, 16, 17), ramp(HEART))
    icon.ellipse((16, 9, 25, 17), ramp(HEART))
    icon.poly([(7, 14), (25, 14), (16, 25)], ramp(HEART))
    icon.dots([(10, 11), (11, 11)], (255, 200, 210))
    return icon


@item("taming_treat")
def taming_treat():
    # A bone-shaped biscuit, golden baked, with a little heart iced on it.
    icon = Icon()
    t = ramp("d8a060")
    icon.rect((8, 13, 24, 19), t)
    for (x, y) in ((6, 12), (6, 20), (26, 12), (26, 20)):
        icon.ellipse((x - 4, y - 4, x + 4, y + 4), t)
    icon.dots([(15, 15), (17, 15), (15, 16), (16, 16), (17, 16), (16, 17)], (240, 110, 130))
    return icon


# ============================================================= mount tack

@item("riding_saddle")
def riding_saddle():
    # A brown leather riding saddle: a high cantle, a horn, stirrups.
    icon = Icon()
    t = ramp(LEATHER)
    icon.poly([(3, 18), (6, 10), (12, 13), (20, 13), (25, 7), (29, 9), (28, 18), (16, 22)], t)
    icon.ellipse((22, 4, 28, 10), ramp(DARK_LEATHER))
    icon.line([(10, 19), (9, 27)], 1, ramp(DARK_LEATHER))
    icon.rect((6, 27, 12, 29), ramp(IRON))
    icon.poly([(5, 20), (27, 20), (25, 24), (7, 24)], ramp(CLOTH_RED))
    return icon


@item("racing_saddle")
def racing_saddle():
    # A small light racing saddle, low and flat, on a blue cloth.
    icon = Icon()
    icon.poly([(2, 20), (30, 20), (28, 26), (4, 26)], ramp(CLOTH_BLUE))
    icon.poly([(7, 18), (10, 13), (22, 13), (26, 16), (24, 20), (8, 20)], ramp("a87a50"))
    icon.line([(16, 21), (16, 29)], 1, ramp(DARK_LEATHER))
    icon.rect((13, 28, 19, 30), ramp(SILVER))
    return icon


@item("heartwood_saddle")
def heartwood_saddle():
    # A saddle with a frame of red heartwood, gold studs, a crimson seat.
    icon = Icon()
    icon.poly([(3, 18), (6, 10), (12, 13), (20, 13), (25, 7), (29, 9), (28, 18), (16, 22)], ramp("6a2a24"))
    icon.poly([(8, 13), (22, 13), (20, 17), (10, 17)], ramp(HEART))
    icon.ellipse((22, 4, 28, 10), ramp("8a3a30"))
    for x in (6, 11, 21, 26):
        icon.dots([(x, 16)], _c(GOLD))
    icon.line([(10, 19), (9, 27)], 1, ramp(DARK_LEATHER))
    icon.rect((6, 27, 12, 29), ramp(GOLD))
    return icon


@item("padded_barding")
def padded_barding():
    # Quilted cloth horse armour: a padded blanket stitched in diamonds.
    icon = Icon()
    icon.poly([(2, 8), (30, 8), (28, 26), (22, 22), (16, 27), (10, 22), (4, 26)], ramp("c8b890"))
    for k in range(-2, 4):
        icon.line([(4 + k * 7, 8), (12 + k * 7, 24)], 1, ramp("a89870"))
        icon.line([(12 + k * 7, 8), (4 + k * 7, 24)], 1, ramp("a89870"))
    icon.rect((2, 6, 30, 9), ramp(LEATHER))
    return icon


@item("iron_barding")
def iron_barding():
    # Iron horse armour: overlapping plates down a neck piece and a
    # chamfron for the face.
    icon = Icon()
    t = ramp(IRON)
    for k in range(4):
        icon.poly([(3 + k * 3, 6 + k * 5), (15 + k * 2, 4 + k * 5), (16 + k * 2, 10 + k * 5), (4 + k * 3, 12 + k * 5)], t)
    icon.poly([(20, 3), (29, 6), (28, 16), (24, 19), (20, 12)], t)
    icon.dots([(24, 9), (25, 9)], (20, 20, 28))
    icon.dots([(22, 5), (23, 5)], t[0])
    return icon


@item("heartsteel_barding")
def heartsteel_barding():
    # Crimson heartsteel horse armour with gold trim and a heart crest on
    # the chamfron.
    icon = Icon()
    t = ramp("c8404e")
    for k in range(4):
        icon.poly([(3 + k * 3, 6 + k * 5), (15 + k * 2, 4 + k * 5), (16 + k * 2, 10 + k * 5), (4 + k * 3, 12 + k * 5)], t)
        icon.line([(3 + k * 3, 6 + k * 5), (15 + k * 2, 4 + k * 5)], 1, ramp(GOLD))
    icon.poly([(20, 3), (29, 6), (28, 16), (24, 19), (20, 12)], t)
    icon.ellipse((22, 6, 26, 10), ramp("ff5a6a"))
    return icon


# =============================================================== trinkets

@item("hunters_circlet")
def hunters_circlet():
    # A circlet of braided leather and brass with a wolf's tooth at the
    # brow.
    icon = Icon()
    icon.ring((3, 8, 29, 24), 3, ramp("c8a060"))
    for a in range(0, 360, 30):
        x = round(16 + math.cos(math.radians(a)) * 12)
        y = round(16 + math.sin(math.radians(a)) * 7)
        icon.dots([(x, y)], (120, 80, 40))
    icon.poly([(14, 22), (18, 22), (16, 30)], ramp(BONE))
    return icon


@item("scholars_band")
def scholars_band():
    # A blue headband with a silver clasp holding a small lens.
    icon = Icon()
    icon.ring((3, 9, 29, 25), 3, ramp("7a9ae0"))
    icon.ellipse((11, 17, 21, 27), ramp(SILVER))
    icon.ellipse((13, 19, 19, 25), ramp("c8e8ff"))
    icon.dots([(14, 20)], WHITE)
    return icon


@item("cooks_kerchief")
def cooks_kerchief():
    # A red-and-white checked kerchief knotted at one corner.
    icon = Icon()
    icon.poly([(2, 8), (30, 8), (16, 28)], ramp("d86a4a"))
    for y in range(9, 22, 3):
        for x in range(4 + (y % 2) * 2, 29, 4):
            icon.dots([(x, y), (x + 1, y)], (250, 240, 230))
    icon.ellipse((24, 3, 30, 10), ramp("d86a4a"))
    return icon


@item("woodwrights_apron")
def woodwrights_apron():
    # A brown leather apron with a pocket holding a pencil and a chisel.
    icon = Icon()
    icon.line([(10, 2), (8, 8)], 1, ramp(DARK_LEATHER))
    icon.line([(22, 2), (24, 8)], 1, ramp(DARK_LEATHER))
    icon.poly([(8, 8), (24, 8), (27, 30), (5, 30)], ramp("a07040"))
    icon.rect((10, 17, 22, 25), ramp("8a5a34"))
    icon.line([(13, 13), (13, 18)], 1, ramp("e0c040"))
    icon.line([(18, 12), (18, 18)], 1, ramp(STEEL))
    icon.line([(2, 12), (30, 12)], 1, ramp(DARK_LEATHER))
    return icon


@item("smiths_vest")
def smiths_vest():
    # A heavy grey smith's vest with scorch marks and riveted straps.
    icon = Icon()
    icon.poly([(7, 6), (12, 3), (20, 3), (25, 6), (26, 29), (6, 29)], ramp("6a6a78"))
    icon.poly([(12, 3), (16, 10), (20, 3)], ramp("3a3a44"))
    for y in (14, 21):
        icon.rect((6, y, 26, y + 1), ramp(DARK_LEATHER))
        icon.dots([(9, y), (23, y)], _c(SILVER))
    icon.dots([(10, 24), (11, 25), (19, 9), (20, 10)], (40, 32, 30))
    return icon


@item("alchemists_bandolier")
def alchemists_bandolier():
    # A diagonal leather strap with four small potion vials in loops.
    icon = Icon()
    icon.line([(3, 6), (29, 26)], 5, ramp(DARK_LEATHER))
    for i, col in enumerate(("5ab08a", "d8303e", "3a6ae0", "f0c040")):
        x, y = 8 + i * 6, 10 + round(i * 4.6)
        icon.rect((x - 2, y - 6, x + 2, y + 2), ramp("d8eef4"))
        icon.rect((x - 2, y - 3, x + 2, y + 2), ramp(col))
        icon.rect((x - 1, y - 8, x + 1, y - 6), ramp(WOOD))
    return icon


@item("wayfarers_anklet")
def wayfarers_anklet():
    # A woven cord anklet with a brass bell and a little compass charm.
    icon = Icon()
    icon.ring((4, 6, 28, 22), 2, ramp("c8b070"))
    icon.ellipse((7, 20, 13, 26), ramp(GOLD))
    icon.ellipse((17, 20, 27, 30), ramp(SILVER))
    icon.line([(22, 22), (22, 28)], 1, ramp(CLOTH_RED))
    icon.dots([(22, 25)], (40, 40, 50))
    return icon


@item("tide_charm")
def tide_charm():
    # A spiral sea shell on a cord, teal and pearly.
    icon = Icon()
    icon.line([(6, 2), (14, 10)], 1, ramp("c8b070"))
    icon.ellipse((8, 8, 28, 28), ramp("5ac0d0"))
    for r in (3, 6):
        icon.ring((18 - r, 18 - r, 18 + r, 18 + r), 1, ramp("e8f8f8"))
    icon.dots([(12, 12), (13, 11)], WHITE)
    return icon


@item("quickstep_spurs")
def quickstep_spurs():
    # A pair of silver spurs with star rowels.
    icon = Icon()
    for (x0, y0) in ((2, 6), (14, 16)):
        icon.ring((x0, y0, x0 + 14, y0 + 10), 2, ramp(SILVER))
        icon.line([(x0 + 13, y0 + 5), (x0 + 16, y0 + 5)], 1, ramp(SILVER))
        cx, cy = x0 + 17, y0 + 5
        for a in range(0, 360, 45):
            icon.put(round(cx + math.cos(math.radians(a)) * 2), round(cy + math.sin(math.radians(a)) * 2), _c("d0d4e0"))
    return icon


@item("miners_gauntlets")
def miners_gauntlets():
    # A pair of thick brown work gloves with iron knuckle plates.
    icon = Icon()
    for x0 in (2, 16):
        icon.poly([(x0 + 1, 30), (x0 + 1, 14), (x0 + 3, 8), (x0 + 12, 8), (x0 + 13, 14), (x0 + 12, 30)], ramp("8a7a6a"))
        icon.rect((x0 + 2, 9, x0 + 12, 13), ramp(IRON))
        icon.rect((x0, 24, x0 + 13, 30), ramp(DARK_LEATHER))
    return icon


@item("duelists_grips")
def duelists_grips():
    # Fine red fencing gloves with gold-stitched cuffs.
    icon = Icon()
    for x0 in (2, 16):
        icon.poly([(x0 + 2, 30), (x0 + 1, 12), (x0 + 3, 4), (x0 + 11, 4), (x0 + 12, 12), (x0 + 11, 30)], ramp("b04a5a"))
        icon.rect((x0, 22, x0 + 13, 26), ramp("8a2a3a"))
        icon.line([(x0, 24), (x0 + 13, 24)], 1, ramp(GOLD))
    return icon


@item("brawlers_wraps")
def brawlers_wraps():
    # Two rolls of cloth hand wraps, one unrolled in a strip.
    icon = Icon()
    t = ramp("d8c8a8")
    icon.ellipse((2, 4, 14, 16), t)
    icon.ring((5, 7, 11, 13), 1, [t[3]] * 5)
    icon.ellipse((18, 16, 30, 28), t)
    icon.ring((21, 19, 27, 25), 1, [t[3]] * 5)
    icon.poly([(10, 14), (22, 18), (20, 22), (8, 18)], t)
    icon.dots([(14, 17), (17, 18)], (170, 60, 60))
    return icon


@item("orb_of_awakening")
def orb_of_awakening():
    # The Orb of Awakening: a gold-ringed glass sphere with a slow fire
    # turning inside.
    icon = Icon()
    icon.ellipse((5, 5, 27, 27), ramp("f0d070"))
    icon.ellipse((8, 8, 24, 24), ramp("f08a3a"))
    icon.ellipse((12, 11, 20, 19), ramp("fff0b0"))
    icon.ring((3, 13, 29, 19), 1, ramp(GOLD))
    icon.sparkle(11, 9)
    icon.dots([(20, 22), (9, 18)], (255, 240, 200))
    return icon


# =========================================================== quest things

@item("bedroll")
def bedroll():
    # A rolled red blanket tied with two leather straps.
    icon = Icon()
    t = ramp(CLOTH_RED)
    icon.rect((6, 10, 26, 24), t)
    icon.ellipse((2, 10, 10, 24), t)
    icon.ellipse((22, 10, 30, 24), ramp("d8606a"))
    icon.ring((24, 13, 28, 21), 1, [t[3]] * 5)
    for x in (10, 20):
        icon.rect((x, 9, x + 2, 25), ramp(DARK_LEATHER))
    return icon


@item("lull_doll")
def lull_doll():
    # Number 31's doll: a small worn rag doll with button eyes, one ear
    # mended with red thread.
    icon = Icon()
    t = ramp("f4f0e8")
    icon.ellipse((9, 3, 23, 15), t)
    icon.poly([(10, 14), (22, 14), (25, 26), (7, 26)], ramp("c8b8a8"))
    for (a, b) in (((10, 16), (4, 22)), ((22, 16), (28, 22)), ((12, 25), (11, 30)), ((20, 25), (21, 30))):
        icon.line([a, b], 2, t)
    icon.dots([(13, 8), (19, 8)], (40, 30, 40))
    icon.dots([(15, 11), (16, 12), (17, 11)], (150, 110, 100))
    icon.dots([(22, 5), (23, 6), (22, 7)], (200, 40, 50))
    return icon


@item("noble_mask")
def noble_mask():
    # A white porcelain mask with a fixed smile, gold edging, one crack.
    icon = Icon()
    icon.ellipse((5, 3, 27, 29), ramp("f4f0ea"))
    icon.ring((5, 3, 27, 29), 1, ramp(GOLD))
    icon.ellipse((9, 11, 14, 15), ramp("1a1418"))
    icon.ellipse((18, 11, 23, 15), ramp("1a1418"))
    icon.line([(11, 21), (14, 23), (18, 23), (21, 21)], 1, ramp("c84050"))
    icon.dots([(20, 4), (19, 6), (21, 8), (20, 9)], (150, 140, 140))
    return icon


# =============================================================== gate keys

def _key(icon, colour, bow_shape, teeth):
    t = ramp(colour)
    icon.rect((14, 12, 18, 29), t)
    for (y, w) in teeth:
        icon.rect((18, y, 18 + w, y + 1), t)
    return t


@item("gate_key_e")
def gate_key_e():
    # An E-rank gate key: plain grey iron, a ring bow, one tooth.
    icon = Icon()
    t = _key(icon, "a8a8b0", None, ((25, 3),))
    icon.ring((10, 2, 22, 13), 3, t)
    return icon


@item("gate_key_d")
def gate_key_d():
    # A D-rank gate key: green bronze, a square bow, two teeth.
    icon = Icon()
    t = _key(icon, "7ad07a", None, ((22, 3), (26, 4)))
    icon.rect((10, 2, 22, 13), t)
    icon.rect((13, 5, 19, 10), [(0, 0, 0)] * 5)
    for p in [p for p, c in icon.colour.items() if c == (0, 0, 0)]:
        del icon.colour[p]
        icon.part.pop(p, None)
    return icon


@item("gate_key_c")
def gate_key_c():
    # A C-rank gate key: blue steel, a diamond bow with a blue stone.
    icon = Icon()
    t = _key(icon, "6aa8f0", None, ((21, 3), (24, 2), (27, 4)))
    icon.poly([(16, 1), (23, 7), (16, 13), (9, 7)], t)
    icon.ellipse((14, 5, 18, 9), ramp("3a6ae0"))
    return icon


@item("gate_key_b")
def gate_key_b():
    # A B-rank gate key: violet metal, a bow like a star, glowing.
    icon = Icon()
    t = _key(icon, "b07af0", None, ((21, 4), (25, 3), (28, 2)))
    for a in range(5):
        ang = math.radians(-90 + a * 72)
        icon.poly([(16, 7), (16 + math.cos(ang) * 7 - math.sin(ang) * 2, 7 + math.sin(ang) * 7 + math.cos(ang) * 2),
                   (16 + math.cos(ang) * 7, 7 + math.sin(ang) * 7)], t)
    _glow(icon, [(4, 6), (28, 8)], "d8b0ff")
    return icon


@item("gate_key_a")
def gate_key_a():
    # An A-rank gate key: orange-gold with a sun-shaped bow and a red gem.
    icon = Icon()
    t = _key(icon, "f0a050", None, ((20, 3), (23, 4), (26, 2), (28, 3)))
    icon.ellipse((9, 1, 23, 14), t)
    for a in range(0, 360, 45):
        icon.put(round(16 + math.cos(math.radians(a)) * 9), round(7 + math.sin(math.radians(a)) * 8), t[1])
    icon.ellipse((13, 4, 19, 10), ramp("e04848"))
    return icon


@item("gate_key_s")
def gate_key_s():
    # An S-rank gate key: red-black and crowned, a burning eye in its bow.
    icon = Icon()
    t = _key(icon, "f05a4a", None, ((19, 4), (22, 3), (25, 4), (28, 3)))
    icon.poly([(8, 13), (8, 4), (11, 7), (13, 1), (16, 6), (19, 1), (21, 7), (24, 4), (24, 13)], ramp("2a1a1a"))
    icon.ellipse((12, 7, 20, 12), ramp("f05a4a"))
    icon.rect((15, 7, 16, 12), ramp("1a0a0a"))
    _glow(icon, [(13, 0), (19, 0), (4, 8), (28, 8)], "ff8a6a")
    return icon


# ================================================================== odds

@item("gold_coins")
def gold_coins():
    # A heap of gold coins, a few standing on edge, one showing a crown.
    icon = Icon()
    g = ramp(GOLD)
    for (x, y) in ((9, 22), (17, 23), (24, 21), (13, 18), (20, 17)):
        icon.ellipse((x - 6, y - 3, x + 6, y + 3), g)
        icon.ring((x - 4, y - 2, x + 4, y + 2), 1, [g[3]] * 5)
    icon.ellipse((10, 4, 22, 16), g)
    icon.dots([(14, 9), (16, 8), (18, 9), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10)], g[4])
    icon.sparkle(24, 6)
    return icon


@item("dungeon_key")
def dungeon_key():
    # A big old iron dungeon key with a skull-shaped bow.
    icon = Icon()
    t = ramp(IRON)
    icon.ellipse((3, 3, 15, 14), ramp(BONE))
    icon.dots([(6, 8), (7, 8), (11, 8), (12, 8)], (30, 20, 20))
    icon.rect((7, 13, 11, 15), ramp(BONE))
    icon.poly([(13, 13), (16, 10), (29, 23), (26, 26)], t)
    icon.rect((22, 24, 25, 29), t)
    icon.rect((26, 20, 30, 22), t)
    return icon


@item("blood_token")
def blood_token():
    # A dark red coin stamped with a blood drop, its edge notched.
    icon = Icon()
    icon.ellipse((4, 4, 28, 28), ramp("a03040"))
    icon.ring((6, 6, 26, 26), 1, ramp("6e1a2a"))
    icon.poly([(16, 8), (21, 16), (20, 21), (16, 23), (12, 21), (11, 16)], ramp("e05060"))
    icon.dots([(14, 16)], (255, 190, 200))
    return icon


@item("festival_token")
def festival_token():
    # A bright gold festival token with a ribbon and a star in its middle.
    icon = Icon()
    icon.poly([(10, 20), (6, 31), (11, 28), (13, 31), (14, 22)], ramp(CLOTH_RED))
    icon.poly([(22, 20), (26, 31), (21, 28), (19, 31), (18, 22)], ramp(CLOTH_BLUE))
    icon.ellipse((5, 2, 27, 24), ramp("f0c860"))
    pts = []
    for a in range(10):
        r = 7 if a % 2 == 0 else 3
        ang = math.radians(-90 + a * 36)
        pts.append((16 + math.cos(ang) * r, 13 + math.sin(ang) * r))
    icon.poly(pts, ramp("fff0b0"))
    return icon


@item("treasure_map")
def treasure_map():
    # A curling parchment map with a dotted path to a red X.
    icon = Icon()
    t = ramp("e8d8a8")
    icon.poly([(4, 5), (27, 3), (29, 26), (6, 29)], t)
    icon.ellipse((2, 3, 8, 9), t)
    icon.ellipse((25, 23, 31, 29), t)
    for (x, y) in ((9, 22), (11, 19), (14, 18), (17, 15), (19, 12)):
        icon.dots([(x, y)], (120, 90, 60))
    icon.line([(20, 7), (25, 12)], 1, ramp(CLOTH_RED))
    icon.line([(25, 7), (20, 12)], 1, ramp(CLOTH_RED))
    icon.dots([(9, 9), (10, 9), (11, 10)], (90, 140, 200))
    return icon


@item("rowboat")
def rowboat():
    # A small wooden rowboat with two oars resting across it.
    icon = Icon()
    icon.poly([(1, 14), (31, 14), (26, 24), (6, 24)], ramp(WOOD))
    icon.poly([(4, 14), (28, 14), (26, 17), (6, 17)], ramp(DARK_WOOD))
    icon.line([(1, 17), (31, 17)], 1, ramp(PALE_WOOD))
    for (a, b) in (((6, 8), (24, 26)), ((26, 8), (8, 26))):
        icon.line([a, b], 1, ramp(PALE_WOOD))
    icon.ellipse((3, 25, 29, 30), ramp("5a8ac8"))
    return icon


@item("bandage")
def bandage():
    # A rolled white linen bandage with its end trailing and a red cross.
    icon = Icon()
    t = ramp("f4f0ea")
    icon.ellipse((4, 6, 22, 24), t)
    icon.ring((8, 10, 18, 20), 1, [t[3]] * 5)
    icon.poly([(18, 18), (28, 22), (27, 28), (16, 23)], t)
    icon.rect((22, 22, 26, 23), ramp(CLOTH_RED))
    icon.rect((23, 21, 25, 25), ramp(CLOTH_RED))
    return icon


@item("sand_sack")
def sand_sack():
    # A burlap sack of sand tied at the neck, a little spilling out.
    icon = Icon()
    t = ramp("c8b080")
    icon.ellipse((4, 10, 28, 30), t)
    icon.poly([(11, 11), (21, 11), (19, 5), (13, 5)], t)
    icon.rect((11, 9, 21, 11), ramp(LEATHER))
    icon.poly([(26, 25), (31, 29), (24, 29)], ramp("e0c890"))
    icon.scatter(set(icon.colour), t[3], 0.08, 2)
    return icon


@item("water_bucket")
def water_bucket():
    # A wooden bucket bound with iron, full of water, a rope handle.
    icon = Icon()
    icon.line([(6, 10), (16, 2), (26, 10)], 1, ramp("c8a870"))
    icon.poly([(5, 10), (27, 10), (24, 29), (8, 29)], ramp(WOOD))
    for y in (14, 24):
        icon.rect((6, y, 26, y + 1), ramp(DARK_IRON))
    icon.ellipse((5, 7, 27, 13), ramp("5a8ac8"))
    icon.dots([(10, 9), (11, 9)], WHITE)
    return icon
