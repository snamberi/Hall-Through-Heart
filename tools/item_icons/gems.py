"""Gems: seven kinds, five grades each (Chipped, Flawed, plain, Flawless,
Perfect), every one drawn on its own. Each kind keeps its own cut through
the grades so it reads at a glance: ruby an oval cushion, sapphire a pear,
emerald a step-cut octagon, topaz a long pendeloque, amethyst crystal
points, diamond a brilliant seen from the side, garnet a round
dodecahedron. A chipped gem is a broken shard, a flawed one small with a
crack, then cut, then large and clean, then perfect in a gold setting.
"""
from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import GOLD, WHITE

RUBY, SAPPHIRE, EMERALD, TOPAZ = "e0303e", "3a6ae0", "30b860", "f0a830"
AMETHYST, DIAMOND, GARNET = "a050e0", "e8f4ff", "b02848"
ROCK = "6e6a78"


def _ln(icon, a, b, colour):
    """Recolours the pixels already drawn along a line: a facet edge."""
    colour = hex_rgb(colour) if isinstance(colour, str) else colour
    (x0, y0), (x1, y1) = a, b
    n = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(n + 1):
        p = (round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n))
        if p in icon.colour:
            icon.colour[p] = colour


def _cushion(icon, cx, cy, rx, ry, t, table=0.45, sectors=8):
    """A faceted oval: a flat table in the middle and a ring of facets
    round it, each facet lit by how much it faces the upper left."""
    import math
    pix = {(x, y) for y in range(32) for x in range(32) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0}
    icon.shade(pix, t)
    light = math.atan2(-1, -1)
    for (x, y) in pix:
        nx, ny = (x - cx) / rx, (y - cy) / ry
        r = math.hypot(nx, ny)
        if r <= table - 0.1:
            tone = 1 if nx + ny > -0.3 else 0
        elif r <= table + 0.05:
            # the table's rim: lit on the upper left, dark on the lower right
            tone = 0 if nx + ny < -0.1 else 3
        else:
            a = math.atan2(ny, nx)
            sector = round(a / (2 * math.pi) * sectors) % sectors
            mid = sector * 2 * math.pi / sectors
            f = math.cos(mid - light)
            tone = 0 if f > 0.75 else 1 if f > 0.2 else 2 if f > -0.35 else 3 if f > -0.8 else 4
            # neighbouring facets alternate a step, so the cut shows
            tone = min(tone + sector % 2, 4)
            if r > 0.86 and tone < 2 and nx + ny > 0:
                tone = 2
        icon.colour[(x, y)] = t[tone]
    return pix


def _glint(icon, pts):
    icon.dots(pts, WHITE)


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, hex_rgb(colour), part=False)
            icon.no_outline.add((x, y))


# ======================================================================= ruby

@item("ruby_1")
def ruby_1():
    # A chipped ruby: a broken red shard, a glassy lit break across its
    # top, its other faces turning away into shade.
    icon = Icon()
    t = ramp(RUBY)
    icon.poly([(10, 15), (14, 10), (20, 11), (23, 17), (19, 23), (12, 22)], t)
    icon.poly([(16, 16), (23, 17), (19, 23), (14, 22)], [t[3]] * 5, flat=True, rim=False)
    icon.poly([(10, 15), (16, 16), (14, 22), (12, 22)], [t[2]] * 5, flat=True, rim=False)
    icon.poly([(14, 10), (20, 11), (22, 16), (16, 16), (11, 15)], [t[1]] * 5, flat=True, rim=False)
    _ln(icon, (16, 16), (14, 22), t[4])
    _ln(icon, (11, 15), (22, 16), t[0])
    _glint(icon, [(15, 12), (16, 12)])
    return icon


@item("ruby_2")
def ruby_2():
    # A flawed ruby: a small cushion, cloudy, a white crack across it.
    icon = Icon()
    t = ramp(RUBY)
    icon.ellipse((10, 11, 22, 21), t)
    icon.ellipse((13, 13, 19, 18), [ramp(mix(hex_rgb(RUBY), (255, 255, 255), 0.2))[1]] * 5, flat=True, rim=False)
    _ln(icon, (12, 14), (19, 19), "f0c8cc")
    _glint(icon, [(13, 13)])
    return icon


@item("ruby_3")
def ruby_3():
    # A cut ruby: an oval cushion, a bright table, a ring of facets that
    # catch the light on the upper left and fall to deep red below.
    icon = Icon()
    t = ramp(RUBY)
    _cushion(icon, 16, 16, 8.4, 7.4, t)
    _glint(icon, [(13, 13), (14, 13), (13, 14)])
    return icon


@item("ruby_4")
def ruby_4():
    # A flawless ruby: a large cushion with a double ring of facets, a
    # bright table, a sparkle.
    icon = Icon()
    t = ramp(RUBY)
    pix = _cushion(icon, 16, 16, 10.4, 9.4, t, table=0.4, sectors=12)
    _glint(icon, [(12, 12), (13, 12), (12, 13)])
    icon.sparkle(25, 6)
    return icon


@item("ruby_5")
def ruby_5():
    # A perfect ruby held in four gold claws, light glowing round it.
    icon = Icon()
    t = ramp(RUBY)
    g = ramp(GOLD)
    icon.ellipse((5, 6, 27, 26), t)
    icon.ellipse((10, 11, 22, 21), [ramp(mix(hex_rgb(RUBY), (255, 255, 255), 0.3))[1]] * 5, flat=True, rim=False)
    for a, b in (((10, 11), (6, 7)), ((22, 11), (26, 7)), ((10, 21), (6, 25)), ((22, 21), (26, 25))):
        _ln(icon, a, b, t[0] if a[1] < 16 else t[3])
    for (x, y) in ((6, 9), (25, 9), (6, 22), (25, 22)):
        icon.poly([(x - 1, y - 2), (x + 1, y - 2), (x + 1, y + 2), (x - 1, y + 2)], g)
    _glint(icon, [(12, 12), (13, 12), (12, 13), (14, 13)])
    icon.sparkle(25, 4)
    icon.sparkle(5, 27, (255, 220, 220))
    _halo(icon, [(16, 3), (29, 16), (2, 16), (16, 29)], "ff8a90")
    return icon


# =================================================================== sapphire

@item("sapphire_1")
def sapphire_1():
    # A chipped sapphire: a blue splinter still stuck in grey rock.
    icon = Icon()
    icon.poly([(6, 22), (10, 18), (18, 19), (26, 21), (25, 26), (8, 27)], ramp(ROCK))
    t = ramp(SAPPHIRE)
    icon.poly([(12, 20), (15, 9), (19, 12), (20, 20)], t)
    icon.poly([(15, 9), (19, 12), (16, 15)], [t[1]] * 5, flat=True, rim=False)
    _glint(icon, [(15, 11)])
    return icon


@item("sapphire_2")
def sapphire_2():
    # A flawed sapphire: a small pear, a cloudy pale patch inside.
    icon = Icon()
    t = ramp(SAPPHIRE)
    icon.poly([(16, 9), (20, 15), (21, 19), (18, 22), (14, 22), (11, 19), (12, 15)], t)
    icon.ellipse((14, 16, 18, 20), [mix(hex_rgb(SAPPHIRE), (230, 236, 255), 0.55)] * 5, flat=True, rim=False)
    _glint(icon, [(15, 12)])
    return icon


@item("sapphire_3")
def sapphire_3():
    # A pear-cut sapphire: pointed above, round below, a long table.
    icon = Icon()
    t = ramp(SAPPHIRE)
    icon.poly([(16, 6), (21, 13), (23, 19), (21, 24), (16, 26), (11, 24), (9, 19), (11, 13)], t)
    icon.poly([(16, 11), (19, 16), (19, 21), (13, 21), (13, 16)], [ramp(mix(hex_rgb(SAPPHIRE), (255, 255, 255), 0.25))[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 11), (16, 6)), ((13, 21), (11, 24)), ((19, 21), (21, 24)), ((13, 16), (10, 16)), ((19, 16), (22, 16))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _glint(icon, [(14, 16), (14, 17), (15, 15)])
    return icon


@item("sapphire_4")
def sapphire_4():
    # A flawless sapphire: a big pear, deep blue, a star of light inside.
    icon = Icon()
    t = ramp(SAPPHIRE)
    icon.poly([(16, 4), (22, 12), (25, 19), (23, 25), (16, 28), (9, 25), (7, 19), (10, 12)], t)
    icon.poly([(16, 10), (20, 16), (20, 22), (12, 22), (12, 16)], [ramp(mix(hex_rgb(SAPPHIRE), (255, 255, 255), 0.25))[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 10), (16, 4)), ((12, 22), (9, 25)), ((20, 22), (23, 25)), ((12, 16), (8, 17)), ((20, 16), (24, 17)), ((16, 22), (16, 28))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _ln(icon, (14, 19), (18, 19), WHITE)
    _ln(icon, (16, 17), (16, 21), WHITE)
    icon.sparkle(24, 7)
    return icon


@item("sapphire_5")
def sapphire_5():
    # A perfect sapphire hanging from a gold bail, a star in it, blue light.
    icon = Icon()
    t = ramp(SAPPHIRE)
    g = ramp(GOLD)
    icon.ring((13, 1, 19, 7), 1, g)
    icon.poly([(16, 6), (22, 13), (25, 20), (23, 26), (16, 29), (9, 26), (7, 20), (10, 13)], t)
    icon.poly([(13, 6), (19, 6), (16, 10)], g)
    icon.poly([(16, 12), (20, 17), (20, 23), (12, 23), (12, 17)], [ramp(mix(hex_rgb(SAPPHIRE), (255, 255, 255), 0.3))[1]] * 5, flat=True, rim=False)
    for a, b in (((12, 23), (9, 26)), ((20, 23), (23, 26)), ((12, 17), (8, 18)), ((20, 17), (24, 18)), ((16, 23), (16, 29))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _ln(icon, (13, 20), (19, 20), WHITE)
    _ln(icon, (16, 17), (16, 23), WHITE)
    icon.sparkle(26, 9)
    _halo(icon, [(4, 20), (28, 20), (16, 31), (6, 12), (27, 13)], "8ab0ff")
    return icon


# ==================================================================== emerald

@item("emerald_1")
def emerald_1():
    # A chipped emerald: a green prism snapped off, its broken end pale.
    icon = Icon()
    t = ramp(EMERALD)
    icon.poly([(10, 12), (17, 9), (22, 14), (21, 21), (14, 23), (10, 19)], t)
    icon.poly([(10, 12), (17, 9), (14, 14)], [mix(hex_rgb(EMERALD), (255, 255, 255), 0.4)] * 5, flat=True, rim=False)
    _ln(icon, (14, 14), (14, 23), t[3])
    return icon


@item("emerald_2")
def emerald_2():
    # A flawed emerald: a small step-cut octagon, its steps lit on the
    # upper left, a pale crack running through the table.
    icon = Icon()
    t = ramp(EMERALD)
    icon.poly([(12, 10), (20, 10), (22, 12), (22, 20), (20, 22), (12, 22), (10, 20), (10, 12)], t)
    icon.rect((12, 12, 20, 20), [t[2]] * 5, flat=True, rim=False)
    icon.rect((14, 14, 18, 18), [t[1]] * 5, flat=True, rim=False)
    for a, b in (((12, 10), (14, 14)), ((20, 10), (18, 14)), ((12, 22), (14, 18)), ((20, 22), (18, 18))):
        _ln(icon, a, b, t[0] if a[1] < 16 else t[3])
    _ln(icon, (13, 19), (19, 13), "b8f0c8")
    _glint(icon, [(14, 14)])
    return icon


@item("emerald_3")
def emerald_3():
    # A step-cut emerald: an octagon with corners cut, bands of steps
    # down to a long flat table.
    icon = Icon()
    t = ramp(EMERALD)
    icon.poly([(10, 7), (22, 7), (25, 10), (25, 22), (22, 25), (10, 25), (7, 22), (7, 10)], t)
    icon.poly([(11, 10), (21, 10), (22, 11), (22, 21), (21, 22), (11, 22), (10, 21), (10, 11)], [t[2]] * 5, flat=True, rim=False)
    icon.rect((13, 13, 19, 19), [t[1]] * 5, flat=True, rim=False)
    for a, b in (((10, 7), (13, 13)), ((22, 7), (19, 13)), ((10, 25), (13, 19)), ((22, 25), (19, 19))):
        _ln(icon, a, b, t[0] if a[1] < 16 else t[3])
    _glint(icon, [(14, 14), (15, 14), (14, 15)])
    return icon


@item("emerald_4")
def emerald_4():
    # A flawless emerald: a large clear octagon, three rings of steps.
    icon = Icon()
    t = ramp(EMERALD)
    icon.poly([(9, 4), (23, 4), (27, 8), (27, 24), (23, 28), (9, 28), (5, 24), (5, 8)], t)
    icon.poly([(10, 7), (22, 7), (24, 9), (24, 23), (22, 25), (10, 25), (8, 23), (8, 9)], [t[2]] * 5, flat=True, rim=False)
    icon.poly([(11, 10), (21, 10), (21, 22), (11, 22)], [t[1]] * 5, flat=True, rim=False)
    icon.rect((13, 12, 19, 20), [ramp(mix(hex_rgb(EMERALD), (255, 255, 255), 0.25))[1]] * 5, flat=True, rim=False)
    for a, b in (((9, 4), (13, 12)), ((23, 4), (19, 12)), ((9, 28), (13, 20)), ((23, 28), (19, 20))):
        _ln(icon, a, b, t[0] if a[1] < 16 else t[3])
    _glint(icon, [(14, 13), (15, 13), (14, 14)])
    icon.sparkle(26, 4)
    return icon


@item("emerald_5")
def emerald_5():
    # A perfect emerald in a gold bezel with a bead at each corner, green
    # light about it.
    icon = Icon()
    t = ramp(EMERALD)
    g = ramp(GOLD)
    icon.poly([(8, 3), (24, 3), (29, 8), (29, 24), (24, 29), (8, 29), (3, 24), (3, 8)], g)
    icon.poly([(9, 5), (23, 5), (27, 9), (27, 23), (23, 27), (9, 27), (5, 23), (5, 9)], t)
    icon.poly([(11, 9), (21, 9), (23, 11), (23, 21), (21, 23), (11, 23), (9, 21), (9, 11)], [t[1]] * 5, flat=True, rim=False)
    icon.rect((13, 12, 19, 20), [ramp(mix(hex_rgb(EMERALD), (255, 255, 255), 0.3))[1]] * 5, flat=True, rim=False)
    for (x, y) in ((5, 5), (26, 5), (5, 26), (26, 26)):
        icon.ellipse((x - 1, y - 1, x + 1, y + 1), g)
    _glint(icon, [(14, 13), (15, 13), (14, 14)])
    icon.sparkle(27, 2)
    _halo(icon, [(16, 0), (0, 16), (31, 16), (16, 31)], "8af0a8")
    return icon


# ====================================================================== topaz

@item("topaz_1")
def topaz_1():
    # A chipped topaz: a golden splinter, its tip broken off square.
    icon = Icon()
    t = ramp(TOPAZ)
    icon.poly([(13, 9), (19, 10), (21, 20), (17, 24), (12, 21)], t)
    icon.poly([(13, 9), (19, 10), (16, 12)], [mix(hex_rgb(TOPAZ), (255, 255, 255), 0.45)] * 5, flat=True, rim=False)
    _ln(icon, (16, 12), (16, 23), t[3])
    return icon


@item("topaz_2")
def topaz_2():
    # A flawed topaz: a small long stone, a bubble and a dark fleck in it.
    icon = Icon()
    t = ramp(TOPAZ)
    icon.poly([(16, 7), (20, 12), (20, 21), (16, 25), (12, 21), (12, 12)], t)
    icon.rect((14, 12, 18, 20), [t[1]] * 5, flat=True, rim=False)
    icon.dots([(15, 15), (17, 18)], t[4])
    icon.dots([(16, 13)], (255, 248, 220))
    return icon


@item("topaz_3")
def topaz_3():
    # A pendeloque topaz: a long hexagon standing upright, a long table.
    icon = Icon()
    t = ramp(TOPAZ)
    icon.poly([(16, 4), (22, 10), (22, 22), (16, 28), (10, 22), (10, 10)], t)
    icon.poly([(16, 9), (19, 12), (19, 20), (16, 23), (13, 20), (13, 12)], [ramp(mix(hex_rgb(TOPAZ), (255, 255, 255), 0.25))[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 9), (16, 4)), ((13, 12), (10, 10)), ((19, 12), (22, 10)), ((13, 20), (10, 22)), ((19, 20), (22, 22)), ((16, 23), (16, 28))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _glint(icon, [(14, 13), (14, 14)])
    return icon


@item("topaz_4")
def topaz_4():
    # A flawless topaz: tall and clear, warm gold, light running down it.
    icon = Icon()
    t = ramp(TOPAZ)
    icon.poly([(16, 2), (24, 9), (24, 23), (16, 30), (8, 23), (8, 9)], t)
    icon.poly([(16, 7), (20, 11), (20, 21), (16, 25), (12, 21), (12, 11)], [ramp(mix(hex_rgb(TOPAZ), (255, 255, 255), 0.25))[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 7), (16, 2)), ((12, 11), (8, 9)), ((20, 11), (24, 9)), ((12, 21), (8, 23)), ((20, 21), (24, 23)), ((16, 25), (16, 30))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _ln(icon, (14, 12), (14, 20), (255, 248, 220))
    icon.sparkle(24, 4)
    return icon


@item("topaz_5")
def topaz_5():
    # A perfect topaz capped in gold top and bottom, glowing like honey.
    icon = Icon()
    t = ramp(TOPAZ)
    g = ramp(GOLD)
    icon.poly([(16, 3), (24, 9), (24, 23), (16, 29), (8, 23), (8, 9)], t)
    icon.poly([(16, 7), (20, 11), (20, 21), (16, 25), (12, 21), (12, 11)], [ramp(mix(hex_rgb(TOPAZ), (255, 255, 255), 0.3))[1]] * 5, flat=True, rim=False)
    icon.poly([(12, 4), (16, 1), (20, 4), (16, 7)], g)
    icon.poly([(12, 28), (16, 25), (20, 28), (16, 31)], g)
    for a, b in (((12, 11), (8, 9)), ((20, 11), (24, 9)), ((12, 21), (8, 23)), ((20, 21), (24, 23))):
        _ln(icon, a, b, t[0] if a[0] <= 16 else t[3])
    _ln(icon, (14, 12), (14, 20), (255, 248, 220))
    icon.sparkle(26, 6)
    _halo(icon, [(4, 16), (28, 16), (5, 8), (27, 24)], "ffd890")
    return icon


# =================================================================== amethyst

@item("amethyst_1")
def amethyst_1():
    # A chipped amethyst: one small violet point poking out of grey rock.
    icon = Icon()
    icon.poly([(5, 20), (11, 16), (20, 17), (27, 20), (26, 26), (7, 27)], ramp(ROCK))
    t = ramp(AMETHYST)
    icon.poly([(13, 20), (14, 12), (16, 9), (18, 12), (19, 20)], t)
    _ln(icon, (16, 10), (16, 19), t[1])
    _glint(icon, [(15, 12)])
    return icon


@item("amethyst_2")
def amethyst_2():
    # A flawed amethyst: two crooked points from a rock, one cracked.
    icon = Icon()
    icon.poly([(5, 21), (11, 18), (21, 18), (27, 21), (25, 27), (7, 27)], ramp(ROCK))
    t = ramp(AMETHYST)
    icon.poly([(10, 21), (11, 12), (13, 9), (15, 12), (15, 21)], t)
    icon.poly([(16, 21), (18, 14), (21, 12), (22, 15), (20, 21)], t)
    _ln(icon, (11, 15), (15, 17), "e0c8f0")
    _glint(icon, [(12, 11)])
    return icon


@item("amethyst_3")
def amethyst_3():
    # An amethyst: a cluster of three clean six-sided points.
    icon = Icon()
    t = ramp(AMETHYST)
    icon.poly([(6, 26), (7, 15), (10, 11), (13, 15), (13, 26)], t)
    icon.poly([(19, 26), (19, 14), (23, 10), (26, 14), (26, 26)], t)
    icon.poly([(12, 27), (12, 10), (16, 4), (20, 10), (20, 27)], t)
    for (x0, y0, y1) in ((16, 5, 26), (10, 12, 25), (23, 11, 25)):
        _ln(icon, (x0, y0), (x0, y1), t[1])
    _glint(icon, [(14, 8), (14, 9)])
    return icon


@item("amethyst_4")
def amethyst_4():
    # A flawless amethyst: an open geode, a rind of grey stone round a
    # hollow lined with violet points.
    icon = Icon()
    icon.ellipse((2, 5, 30, 29), ramp(ROCK))
    icon.ellipse((5, 8, 27, 26), ramp("5a3080"))
    t = ramp(AMETHYST)
    for (x, y, h) in ((9, 21, 6), (13, 23, 8), (17, 23, 9), (21, 21, 7), (11, 15, 4), (19, 14, 5), (15, 17, 6)):
        icon.poly([(x - 2, y), (x - 2, y - h + 2), (x, y - h), (x + 2, y - h + 2), (x + 2, y)], t)
    _glint(icon, [(16, 9), (12, 16)])
    icon.sparkle(25, 6)
    return icon


@item("amethyst_5")
def amethyst_5():
    # A perfect amethyst: one tall double-ended crystal standing in a gold
    # cradle, violet light all round.
    icon = Icon()
    t = ramp(AMETHYST)
    icon.poly([(11, 23), (11, 8), (16, 2), (21, 8), (21, 23), (16, 29)], t)
    _ln(icon, (16, 3), (16, 28), t[1])
    _ln(icon, (13, 8), (13, 23), t[0])
    _ln(icon, (19, 8), (19, 23), t[3])
    icon.poly([(8, 20), (12, 24), (20, 24), (24, 20), (24, 23), (20, 27), (12, 27), (8, 23)], ramp(GOLD))
    _glint(icon, [(14, 7), (14, 8)])
    icon.sparkle(25, 6)
    _halo(icon, [(5, 10), (27, 12), (4, 17), (28, 16), (16, 0)], "d0a0ff")
    return icon


# ==================================================================== diamond

@item("diamond_1")
def diamond_1():
    # A chipped diamond: a small broken crystal, a lit top face, a pale
    # blue side and a shaded underside.
    icon = Icon()
    t = ramp(DIAMOND)
    icon.poly([(11, 15), (15, 10), (21, 12), (22, 18), (16, 23), (11, 20)], t)
    icon.poly([(11, 15), (15, 10), (21, 12), (16, 16)], [t[0]] * 5, flat=True, rim=False)
    icon.poly([(16, 16), (21, 12), (22, 18), (16, 23)], [hex_rgb("a8c8e8")] * 5, flat=True, rim=False)
    icon.poly([(11, 15), (16, 16), (16, 23), (11, 20)], [hex_rgb("cce0f4")] * 5, flat=True, rim=False)
    _ln(icon, (16, 16), (16, 23), "8aa8cc")
    _glint(icon, [(14, 12), (15, 12)])
    return icon


@item("diamond_2")
def diamond_2():
    # A flawed diamond: a small brilliant, faintly yellow, with a dark
    # fleck caught in its pavilion.
    icon = Icon()
    t = ramp("f0ecd0")
    icon.poly([(9, 14), (12, 11), (20, 11), (23, 14), (16, 23)], t)
    _ln(icon, (9, 14), (23, 14), "d8d0a0")
    for a, b in (((12, 11), (14, 14)), ((20, 11), (18, 14)), ((12, 14), (16, 22)), ((20, 14), (16, 22)), ((16, 14), (16, 22))):
        _ln(icon, a, b, "c8bc8a")
    icon.dots([(18, 17)], (70, 60, 52))
    _glint(icon, [(13, 12), (12, 13)])
    return icon


@item("diamond_3")
def diamond_3():
    # A brilliant-cut diamond: a flat table and a crown above the girdle,
    # a deep pointed pavilion below, facets catching blue and white.
    icon = Icon()
    t = ramp(DIAMOND)
    icon.poly([(6, 13), (11, 8), (21, 8), (26, 13), (16, 26)], t)
    _ln(icon, (6, 13), (26, 13), "b8d8f0")
    for a, b in (((11, 8), (13, 13)), ((21, 8), (19, 13)), ((16, 8), (16, 13)), ((11, 13), (16, 25)), ((21, 13), (16, 25)), ((16, 13), (16, 25))):
        _ln(icon, a, b, "a8c8e8")
    _glint(icon, [(12, 10), (13, 10), (9, 12)])
    return icon


@item("diamond_4")
def diamond_4():
    # A flawless diamond: large, its facets split into blue and white
    # planes, rainbow fire at one edge, a sparkle.
    icon = Icon()
    t = ramp(DIAMOND)
    icon.poly([(4, 12), (10, 6), (22, 6), (28, 12), (16, 28)], t)
    _ln(icon, (4, 12), (28, 12), "b8d8f0")
    for a, b in (((10, 6), (12, 12)), ((22, 6), (20, 12)), ((16, 6), (16, 12)), ((8, 12), (16, 27)), ((12, 12), (16, 27)), ((20, 12), (16, 27)), ((24, 12), (16, 27))):
        _ln(icon, a, b, "a8c8e8")
    icon.dots([(21, 16), (22, 15)], (255, 190, 200))
    icon.dots([(20, 18)], (190, 230, 255))
    _glint(icon, [(11, 8), (12, 8), (7, 11)])
    icon.sparkle(26, 4)
    return icon


@item("diamond_5")
def diamond_5():
    # A perfect diamond on a gold ring setting, light bursting from it in
    # four rays.
    icon = Icon()
    t = ramp(DIAMOND)
    icon.poly([(5, 11), (10, 6), (22, 6), (27, 11), (16, 24)], t)
    _ln(icon, (5, 11), (27, 11), "b8d8f0")
    for a, b in (((10, 6), (12, 11)), ((22, 6), (20, 11)), ((16, 6), (16, 11)), ((9, 11), (16, 23)), ((13, 11), (16, 23)), ((19, 11), (16, 23)), ((23, 11), (16, 23))):
        _ln(icon, a, b, "a8c8e8")
    icon.ring((8, 21, 24, 31), 2, ramp(GOLD))
    icon.dots([(21, 14), (20, 15)], (255, 190, 200))
    _glint(icon, [(11, 8), (12, 8), (8, 10)])
    for (x, y) in ((16, 1), (16, 2), (1, 11), (2, 11), (30, 11), (29, 11)):
        if (x, y) not in icon.colour:
            icon.put(x, y, (240, 250, 255), part=False)
            icon.no_outline.add((x, y))
    icon.sparkle(27, 3)
    return icon


# ===================================================================== garnet

@item("garnet_1")
def garnet_1():
    # A chipped garnet: a dark red grain, half a rounded crystal.
    icon = Icon()
    t = ramp(GARNET)
    icon.poly([(11, 16), (14, 11), (20, 11), (22, 16), (18, 21), (13, 21)], t)
    icon.poly([(11, 16), (14, 11), (16, 16)], [t[1]] * 5, flat=True, rim=False)
    _glint(icon, [(14, 13)])
    return icon


@item("garnet_2")
def garnet_2():
    # A flawed garnet: a small round crystal, its faces dull and pitted.
    icon = Icon()
    t = ramp(GARNET)
    icon.poly([(16, 9), (22, 12), (22, 19), (16, 23), (10, 19), (10, 12)], t)
    _ln(icon, (16, 9), (16, 16), t[1])
    _ln(icon, (10, 12), (16, 16), t[1])
    _ln(icon, (22, 12), (16, 16), t[3])
    icon.dots([(13, 19), (19, 18), (18, 13)], t[4])
    return icon


@item("garnet_3")
def garnet_3():
    # A garnet: a round twelve-sided crystal, its diamond-shaped faces lit
    # one by one.
    icon = Icon()
    t = ramp(GARNET)
    icon.poly([(16, 6), (24, 10), (26, 16), (24, 22), (16, 26), (8, 22), (6, 16), (8, 10)], t)
    icon.poly([(16, 10), (20, 16), (16, 22), (12, 16)], [t[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 6), (16, 10)), ((8, 10), (12, 16)), ((24, 10), (20, 16)), ((8, 22), (12, 16)), ((24, 22), (20, 16)), ((16, 26), (16, 22))):
        _ln(icon, a, b, t[0] if a[0] < 16 else t[3])
    _glint(icon, [(15, 12), (14, 13)])
    return icon


@item("garnet_4")
def garnet_4():
    # A flawless garnet: large, wine-dark, faces sharp, a sparkle.
    icon = Icon()
    t = ramp(GARNET)
    icon.poly([(16, 3), (26, 8), (28, 16), (26, 24), (16, 29), (6, 24), (4, 16), (6, 8)], t)
    icon.poly([(16, 8), (22, 16), (16, 24), (10, 16)], [t[1]] * 5, flat=True, rim=False)
    for a, b in (((16, 3), (16, 8)), ((6, 8), (10, 16)), ((26, 8), (22, 16)), ((6, 24), (10, 16)), ((26, 24), (22, 16)), ((16, 29), (16, 24)), ((4, 16), (10, 16)), ((28, 16), (22, 16))):
        _ln(icon, a, b, t[0] if a[0] < 16 else t[3])
    _glint(icon, [(15, 10), (14, 11), (14, 12)])
    icon.sparkle(26, 4)
    return icon


@item("garnet_5")
def garnet_5():
    # A perfect garnet set in a gold rosette of petals, glowing warm red.
    icon = Icon()
    t = ramp(GARNET)
    g = ramp(GOLD)
    for (x, y) in ((16, 3), (28, 16), (16, 29), (4, 16), (7, 7), (25, 7), (7, 25), (25, 25)):
        icon.ellipse((x - 3, y - 3, x + 3, y + 3), g)
    icon.poly([(16, 6), (24, 10), (26, 16), (24, 22), (16, 26), (8, 22), (6, 16), (8, 10)], t)
    icon.poly([(16, 10), (20, 16), (16, 22), (12, 16)], [ramp(mix(hex_rgb(GARNET), (255, 255, 255), 0.3))[1]] * 5, flat=True, rim=False)
    for a, b in (((8, 10), (12, 16)), ((24, 10), (20, 16)), ((8, 22), (12, 16)), ((24, 22), (20, 16))):
        _ln(icon, a, b, t[0] if a[0] < 16 else t[3])
    _glint(icon, [(15, 12), (14, 13)])
    icon.sparkle(28, 3, (255, 220, 200))
    return icon
