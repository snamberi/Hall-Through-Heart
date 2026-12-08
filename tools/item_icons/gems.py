"""Gems: seven kinds, five grades each (Chipped, Flawed, plain, Flawless,
Perfect), every one drawn on its own. Each kind keeps its own cut through
the grades so it reads at a glance: ruby an oval cushion, sapphire a pear,
emerald a step-cut octagon, topaz a long pendeloque, amethyst crystal
points, diamond a brilliant seen from the side, garnet a round
dodecahedron. A chipped gem is a broken shard, a flawed one small with a
crack, then cut, then large and clean, then perfect in a gold setting.

Drawn by hand (hand.py): every cut is a map of facets, and each facet's
tone is chosen by which way it faces: the upper-left facets catch the
light, the lower-right ones fall into the stone's darkest colour.
"""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly

# glint, shine, lit, base, shade, dark
RUBY = ("fff2f4", "ffb4bc", "ff6474", "dc2c44", "a41632", "620c28")
SAPPH = ("f4fbff", "b0dcff", "62a8f8", "3a6ae0", "263ea4", "16205e")
EMER = ("f2fff2", "b0f8b8", "5cd878", "2ea456", "1a7044", "0e4432")
TOPAZ = ("fffce4", "ffe8a0", "ffc850", "f0a030", "c07420", "804818")
AMETH = ("fcf2ff", "e8c0ff", "c488f4", "a050e0", "6e2ca8", "421670")
DIAM = ("ffffff", "f2f8ff", "d8eafa", "b0cce8", "86a6cc", "5a78a4")
GARN = ("ffe0e6", "f48a9e", "d04866", "a02848", "6e1636", "420a24")
GOLD = ("fff0b0", "f6d870", "e0a838", "a86a20")
ROCK = ("c4c0cc", "a09ca8", "7a7684", "56525e")


def _cut(icon, cols, cx, cy, sx, sy, fn):
    """Paints a gem from a facet map: fn(nx, ny) gives the tone index (0
    glint .. 5 dark) at a point of the unit gem, or None outside it."""
    pix = {}
    for y in range(32):
        for x in range(32):
            t = fn((x + 0.5 - cx) / sx, (y + 0.5 - cy) / sy)
            if t is not None:
                pix[(x, y)] = cols[t]
    part(icon, set(pix), cols[3], pix)
    return pix


def _sector(nx, ny, n=8):
    a = math.atan2(ny, nx)
    return int(((a + math.pi) / (2 * math.pi)) * n + 0.5) % n


# facing: left, upper left, up, upper right, right, lower right, down, lower left
RING = (2, 1, 2, 3, 4, 5, 4, 3)
RING2 = (3, 2, 1, 2, 3, 4, 5, 4)


def cushion(table=0.42, rings=1):
    """An oval cushion: an octagonal table, a ring of kite facets round it
    (two rings when rings=2)."""
    def fn(nx, ny):
        r = math.hypot(nx, ny)
        if r > 1:
            return None
        t = table
        if abs(nx) < t and abs(ny) < t and abs(nx) + abs(ny) < t * 1.42:
            return 1 if nx + ny < -0.15 else 2
        s = _sector(nx, ny)
        if rings == 2 and r < 0.7:
            return max(1, RING[(s + 1) % 8] - 1)
        return RING[s]
    return fn


def pear(table=0.45):
    """A pear: pointed above, round below, a pear-shaped table."""
    def inside(nx, ny, k=1.0):
        nx, ny = nx / k, (ny - 0.3) / k + 0.3
        if ny >= 0.3:
            return nx * nx + (ny - 0.3) ** 2 <= 0.49
        if ny < -1:
            return False
        return abs(nx) <= 0.7 * ((ny + 1) / 1.3) ** 0.85

    def fn(nx, ny):
        if not inside(nx, ny):
            return None
        if inside(nx, ny - 0.05, table):
            return 1 if nx + (ny - 0.2) < -0.1 else 2
        return RING[_sector(nx, ny - 0.15)]
    return fn


def step(steps=2, table_glint=True):
    """A step-cut octagon: rings of steps, each side lit by how it faces,
    the inner rings turned the other way, a long flat table."""
    side_t = {"T": 1, "L": 2, "UL": 1, "UR": 3, "R": 4, "B": 5, "LL": 3, "LR": 5}
    side_t2 = {"T": 3, "L": 3, "UL": 2, "UR": 2, "R": 2, "B": 2, "LL": 4, "LR": 1}

    def fn(nx, ny):
        ax, ay = abs(nx), abs(ny)
        if ax > 1 or ay > 1 or ax + ay > 1.6:
            return None
        dx, dy, dd = 1 - ax, 1 - ay, (1.6 - ax - ay) / 1.41
        d = min(dx, dy, dd)
        k = int(d / 0.17)
        if k >= steps:
            return 1 if nx + ny < -0.1 else 2
        if d == dd:
            side = ("U" if ny < 0 else "L") + ("L" if nx < 0 else "R")
            side = {"UL": "UL", "UR": "UR", "LL": "LL", "LR": "LR"}[side]
        elif d == dx:
            side = "L" if nx < 0 else "R"
        else:
            side = "T" if ny < 0 else "B"
        return (side_t if k % 2 == 0 else side_t2)[side]
    return fn


def pendeloque():
    """A long upright hexagon: a long table, bevels down each side, caps."""
    def fn(nx, ny):
        ax, ay = abs(nx), abs(ny)
        if ax > 1 or ay + 0.62 * ax > 1:
            return None
        if ax < 0.42 and ay + 0.62 * ax < 0.66:
            return 2 if nx < -0.05 else 3
        if ay + 0.62 * ax < 0.7 or (ax >= 0.42 and ay < 0.55):
            return 1 if nx < 0 else 4
        if ny < 0:
            return 1 if nx < 0 else 3
        return 3 if nx < 0 else 5
    return fn


def brilliant():
    """A brilliant seen from the side: a crown with its table on top, the
    girdle, a deep pavilion to the point."""
    def fn(nx, ny):
        if ny < -1 or ny > 1:
            return None
        if ny < -0.35:
            hw = 0.55 + 0.45 * (ny + 1) / 0.65
        elif ny < -0.22:
            hw = 1.0
        else:
            hw = 1.0 - (ny + 0.22) / 1.22
        if abs(nx) > hw:
            return None
        u = nx / hw
        if ny < -0.82:
            return 1 if u < 0.2 else 2
        if ny < -0.35:
            return (2, 0, 1, 3, 4)[min(4, int((u + 1) * 2.5))]
        if ny < -0.22:
            return 2 if u < 0 else 4
        return (2, 1, 3, 5)[min(3, int((u + 1) * 2))]
    return fn


def dodeca():
    """A round twelve-faced crystal: a diamond-shaped face to the front,
    six faces round it, each lit as it faces."""
    tones = {0: 2, 1: 1, 2: 3, 3: 4, 4: 5, 5: 4}

    def fn(nx, ny):
        ax, ay = abs(nx), abs(ny)
        if ax > 0.95 or ay + 0.42 * ax > 1.04 or nx * nx + ny * ny > 1.0:
            return None
        if ax / 0.48 + ay / 0.6 <= 1:
            return 1 if nx + ny < -0.12 else 2
        a = math.atan2(ny, nx)
        s = int(((a + math.pi + math.pi / 6) / (2 * math.pi)) * 6) % 6
        return tones[s]
    return fn


def _glint(icon, pts, colour="ffffff"):
    for p in pts:
        if p in icon.colour:
            icon.colour[p] = H(colour)


def _halo(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


def _shard(icon, cols, pts, top, left=None):
    """A broken piece: outline pts, its broken top face `top` lit glassy,
    `left` face lit, the rest in shade, the lowest edge darkest."""
    pix = poly(pts)
    tp = poly(top)
    lf = poly(left) if left else set()
    ys = max(y for _, y in pix)

    def tone(x, y):
        if (x, y) in tp:
            return cols[1] if x + y < sum(top[0]) + 3 else cols[2]
        if (x, y) in lf:
            return cols[2] if (x - 1, y) in pix else cols[3]
        if y >= ys - 1 or (x, y + 1) not in pix:
            return cols[5]
        return cols[4] if (x + 1, y) in pix else cols[5]
    part(icon, pix, cols[3], tone)
    return pix


def _rock(icon, x0, x1, y0, y1):
    """A grey slab of matrix stone, lit along its top."""
    pix = poly([(x0 + 3, y0 + 1), (x0 + 7, y0), (x1 - 8, y0 + 1), (x1 - 3, y0), (x1, y0 + 3), (x1 - 1, y1), (x0 + 2, y1), (x0, y0 + 4)])
    part(icon, pix, ROCK[2], lambda x, y: ROCK[0] if y <= y0 + 1 and x < x1 - 4 else ROCK[1] if y <= y0 + 2 else
         ROCK[3] if (y >= y1 or x >= x1 - 1) else ROCK[2])
    return pix


def _crystal(icon, cols, x0, w, ytip, ybase, lean=0):
    """A six-sided crystal point standing on its base: a lit left face, a
    bright front face, a shaded right face, a pyramid tip."""
    pix = {}
    tip_h = max(2, w // 2 + 1)
    for y in range(ytip, ybase + 1):
        shift = round(lean * (ybase - y) / max(ybase - ytip, 1))
        if y < ytip + tip_h:
            k = (y - ytip + 1) / tip_h
            half = max(0.5, w / 2 * k)
            c = x0 + w / 2 + shift
            for x in range(int(c - half), int(math.ceil(c + half))):
                pix[(x, y)] = cols[1] if x < c - 0.5 else cols[3] if x < c + 0.5 else cols[4]
        else:
            for i in range(w):
                x = x0 + i + shift
                f = i / max(w - 1, 1)
                pix[(x, y)] = cols[2] if f < 0.25 else cols[1] if f < 0.5 else cols[3] if f < 0.8 else cols[5]
    part(icon, set(pix), cols[3], pix)
    return pix


def _claws(icon, pts):
    for (x, y) in pts:
        claw = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        part(icon, claw, GOLD[2], {(x, y): GOLD[0], (x + 1, y): GOLD[1], (x, y + 1): GOLD[2], (x + 1, y + 1): GOLD[3]})


# ------------------------------------------------------------------- ruby

@item("ruby_1")
def ruby_1():
    # A chipped ruby: a broken red shard, a glassy lit break across its
    # top, its other faces turning away into shade.
    icon = Icon()
    _shard(icon, RUBY, [(10, 15), (14, 10), (20, 11), (23, 17), (19, 23), (12, 22)],
           [(14, 10), (20, 11), (18, 15), (12, 15)], [(10, 15), (12, 15), (14, 20), (12, 22)])
    _glint(icon, [(15, 11), (16, 11)])
    return icon


@item("ruby_2")
def ruby_2():
    # A flawed ruby: a small cushion, cloudy, a white crack across it.
    icon = Icon()
    _cut(icon, RUBY, 16, 16, 6.5, 5.5, cushion(0.45))
    paint(icon, [(13, 15), (14, 16), (15, 16), (16, 17), (17, 18)], "f8c8d0")
    _glint(icon, [(14, 13)])
    return icon


@item("ruby_3")
def ruby_3():
    # A cut ruby: an oval cushion, a bright table, a ring of facets that
    # catch the light on the upper left and fall to deep red below.
    icon = Icon()
    _cut(icon, RUBY, 16, 16, 9, 8, cushion())
    _glint(icon, [(13, 13), (14, 13), (13, 14)])
    icon.sparkle(25, 7)
    return icon


@item("ruby_4")
def ruby_4():
    # A flawless ruby: a large cushion with a double ring of facets, a
    # bright table, a sparkle.
    icon = Icon()
    _cut(icon, RUBY, 16, 16, 11.5, 10.5, cushion(0.36, rings=2))
    _glint(icon, [(13, 12), (14, 12), (13, 13), (8, 11)])
    icon.sparkle(27, 4)
    return icon


@item("ruby_5")
def ruby_5():
    # A perfect ruby held in four gold claws, light glowing round it.
    icon = Icon()
    _cut(icon, RUBY, 16, 16, 10.5, 9.5, cushion(0.38, rings=2))
    _claws(icon, [(7, 7), (23, 7), (7, 23), (23, 23)])
    _glint(icon, [(13, 12), (14, 12), (13, 13)])
    _halo(icon, [(3, 15), (28, 16), (16, 3), (15, 28), (5, 9), (26, 24)], "ff9aa4")
    icon.sparkle(27, 4)
    return icon


# --------------------------------------------------------------- sapphire

@item("sapphire_1")
def sapphire_1():
    # A chipped sapphire: a blue splinter still stuck in grey rock.
    icon = Icon()
    _shard(icon, SAPPH, [(12, 21), (15, 8), (19, 12), (20, 21)], [(15, 8), (19, 12), (16, 13)], [(12, 21), (15, 8), (16, 13), (15, 21)])
    _rock(icon, 5, 27, 19, 26)
    _glint(icon, [(15, 10)])
    return icon


@item("sapphire_2")
def sapphire_2():
    # A flawed sapphire: a small pear, a cloudy pale patch inside.
    icon = Icon()
    _cut(icon, SAPPH, 16, 16, 7.5, 8, pear())
    paint(icon, [(15, 17), (16, 17), (15, 18), (16, 18), (17, 18)], "c8d8f4")
    _glint(icon, [(14, 13)])
    return icon


@item("sapphire_3")
def sapphire_3():
    # A pear-cut sapphire: pointed above, round below, a long table.
    icon = Icon()
    _cut(icon, SAPPH, 16, 16.5, 10, 10.5, pear())
    _glint(icon, [(14, 14), (14, 15), (13, 16)])
    icon.sparkle(24, 6)
    return icon


@item("sapphire_4")
def sapphire_4():
    # A flawless sapphire: a big pear, deep blue, a star of light inside.
    icon = Icon()
    _cut(icon, SAPPH, 16, 16, 12, 12.5, pear(0.5))
    paint(icon, [(16, y) for y in range(15, 23)] + [(x, 19) for x in range(12, 21)], SAPPH[1])
    _glint(icon, [(16, 19), (13, 14)])
    icon.sparkle(26, 5)
    return icon


@item("sapphire_5")
def sapphire_5():
    # A perfect sapphire hanging from a gold bail, a star in it, blue light.
    icon = Icon()
    _cut(icon, SAPPH, 16, 18, 10.5, 11, pear(0.5))
    bail = {(15, 2), (16, 2), (14, 3), (17, 3), (14, 4), (17, 4), (15, 5), (16, 5), (15, 6), (16, 6), (15, 7), (16, 7)}
    part(icon, bail, GOLD[2], lambda x, y: GOLD[0] if x < 16 and y < 5 else GOLD[1] if x < 16 else GOLD[3] if y < 5 else GOLD[2])
    paint(icon, [(16, y) for y in range(17, 25)] + [(x, 21) for x in range(12, 21)], SAPPH[1])
    _glint(icon, [(16, 21), (13, 16)])
    _halo(icon, [(4, 18), (27, 19), (8, 10), (24, 10), (16, 31)], "a4d4ff")
    icon.sparkle(26, 5)
    return icon


# ---------------------------------------------------------------- emerald

@item("emerald_1")
def emerald_1():
    # A chipped emerald: a green prism snapped off, its broken end pale.
    icon = Icon()
    _shard(icon, EMER, [(10, 12), (17, 9), (22, 14), (21, 21), (14, 23), (10, 19)],
           [(10, 12), (17, 9), (15, 14)], [(10, 12), (15, 14), (14, 23), (10, 19)])
    _glint(icon, [(13, 11)])
    return icon


@item("emerald_2")
def emerald_2():
    # A flawed emerald: a small step-cut octagon, its steps lit on the
    # upper left, a pale crack running through the table.
    icon = Icon()
    _cut(icon, EMER, 16, 16, 6.5, 6.5, step(1, table_glint=False))
    paint(icon, [(14, 18), (15, 17), (16, 16), (17, 15), (18, 14)], "d4f8dc")
    return icon


@item("emerald_3")
def emerald_3():
    # A step-cut emerald: an octagon with corners cut, bands of steps
    # down to a long flat table.
    icon = Icon()
    _cut(icon, EMER, 16, 16, 9.5, 9.5, step(2))
    _glint(icon, [(13, 13)])
    icon.sparkle(26, 6)
    return icon


@item("emerald_4")
def emerald_4():
    # A flawless emerald: a large clear octagon, three rings of steps.
    icon = Icon()
    _cut(icon, EMER, 16, 16, 12, 12.5, step(3))
    _glint(icon, [(12, 12), (13, 12)])
    icon.sparkle(27, 4)
    return icon


@item("emerald_5")
def emerald_5():
    # A perfect emerald in a gold bezel with a bead at each corner, green
    # light about it.
    icon = Icon()
    bezel = {}
    for y in range(32):
        for x in range(32):
            nx, ny = (x + 0.5 - 16) / 12, (y + 0.5 - 16) / 12
            if abs(nx) <= 1 and abs(ny) <= 1 and abs(nx) + abs(ny) <= 1.6:
                bezel[(x, y)] = GOLD[1] if nx + ny < -0.3 else GOLD[2] if nx + ny < 0.6 else GOLD[3]
    part(icon, set(bezel), GOLD[2], bezel)
    _cut(icon, EMER, 16, 16, 9.8, 9.8, step(2))
    for (x, y) in ((8, 5), (23, 5), (5, 8), (26, 8), (5, 23), (26, 23), (8, 26), (23, 26)):
        bead = {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
        part(icon, bead, GOLD[2], {(x, y): GOLD[0], (x + 1, y): GOLD[1], (x, y + 1): GOLD[1], (x + 1, y + 1): GOLD[3]})
    _glint(icon, [(12, 11)])
    _halo(icon, [(2, 16), (29, 15), (16, 2), (15, 29)], "a0f0ac")
    icon.sparkle(28, 3)
    return icon


# ------------------------------------------------------------------ topaz

@item("topaz_1")
def topaz_1():
    # A chipped topaz: a golden splinter, its tip broken off square.
    icon = Icon()
    _shard(icon, TOPAZ, [(13, 9), (19, 10), (21, 20), (17, 24), (12, 21)], [(13, 9), (19, 10), (16, 12)], [(13, 9), (16, 12), (16, 23), (12, 21)])
    _glint(icon, [(15, 10)])
    return icon


@item("topaz_2")
def topaz_2():
    # A flawed topaz: a small long stone, a bubble and a dark fleck in it.
    icon = Icon()
    _cut(icon, TOPAZ, 16, 16, 5, 9, pendeloque())
    paint(icon, [(15, 13)], "fff4d0")
    paint(icon, [(16, 19)], "6a3a14")
    return icon


@item("topaz_3")
def topaz_3():
    # A pendeloque topaz: a long hexagon standing upright, a long table.
    icon = Icon()
    _cut(icon, TOPAZ, 16, 16, 7, 12, pendeloque())
    _glint(icon, [(14, 10), (14, 11)])
    icon.sparkle(24, 6)
    return icon


@item("topaz_4")
def topaz_4():
    # A flawless topaz: tall and clear, warm gold, light running down it.
    icon = Icon()
    _cut(icon, TOPAZ, 16, 16, 8.5, 14, pendeloque())
    paint(icon, [(14, y) for y in range(9, 21)], TOPAZ[1])
    _glint(icon, [(14, 9), (14, 10)])
    icon.sparkle(26, 5)
    return icon


@item("topaz_5")
def topaz_5():
    # A perfect topaz capped in gold top and bottom, glowing like honey.
    icon = Icon()
    _cut(icon, TOPAZ, 16, 16, 7.5, 12.5, pendeloque())
    for y0, d in ((3, 1), (28, -1)):
        cap = {(x, y0 + d * j) for j in range(3) for x in range(13 + j, 19 - j)} | {(15, y0 - d), (16, y0 - d)}
        part(icon, cap, GOLD[2], lambda x, y: GOLD[0] if x < 15 and y < 16 else GOLD[1] if x < 16 else GOLD[2] if y < 16 else GOLD[3])
    paint(icon, [(14, y) for y in range(10, 20)], TOPAZ[1])
    _glint(icon, [(14, 10)])
    _halo(icon, [(7, 16), (24, 15), (9, 8), (22, 24)], "ffe8a0")
    icon.sparkle(25, 5)
    return icon


# --------------------------------------------------------------- amethyst

@item("amethyst_1")
def amethyst_1():
    # A chipped amethyst: one small violet point poking out of grey rock.
    icon = Icon()
    _crystal(icon, AMETH, 13, 5, 9, 21)
    _rock(icon, 5, 27, 19, 26)
    return icon


@item("amethyst_2")
def amethyst_2():
    # A flawed amethyst: two crooked points from a rock, one cracked.
    icon = Icon()
    _crystal(icon, AMETH, 16, 5, 10, 21, lean=2)
    _crystal(icon, AMETH, 10, 5, 7, 21, lean=-1)
    paint(icon, [(11, 13), (12, 14), (12, 15), (13, 16)], "f0dcff")
    _rock(icon, 4, 28, 19, 26)
    return icon


@item("amethyst_3")
def amethyst_3():
    # An amethyst: a cluster of three clean six-sided points.
    icon = Icon()
    _crystal(icon, AMETH, 5, 7, 11, 27, lean=-2)
    _crystal(icon, AMETH, 20, 7, 10, 27, lean=2)
    _crystal(icon, AMETH, 12, 8, 4, 27)
    _glint(icon, [(15, 7), (14, 9)])
    return icon


@item("amethyst_4")
def amethyst_4():
    # A flawless amethyst: an open geode, a rind of grey stone round a
    # hollow lined with violet points.
    icon = Icon()
    rind = {(x, y) for y in range(32) for x in range(32) if ((x + 0.5 - 16) / 13) ** 2 + ((y + 0.5 - 16) / 11.5) ** 2 <= 1}
    part(icon, rind, ROCK[2], lambda x, y: ROCK[1] if x + y < 26 else ROCK[2] if x + y < 38 else ROCK[3])
    hollow = {(x, y) for (x, y) in rind if ((x + 0.5 - 16) / 10.5) ** 2 + ((y + 0.5 - 16) / 9) ** 2 <= 1}
    pix = {}
    for (x, y) in hollow:
        # small points growing in from the wall toward the middle, each lit
        # on one flank; the far (lower right) wall faces the light, the
        # near wall is in the rim's shadow
        nx, ny = (x + 0.5 - 16) / 10.5, (y + 0.5 - 16) / 9
        r = math.hypot(nx, ny)
        f = ((math.atan2(ny, nx) + math.pi) / (2 * math.pi) * 11) % 1
        far = nx + ny > -0.2
        if 1 - r < 0.62 * (1 - abs(2 * f - 1)):
            pix[(x, y)] = (AMETH[1] if f < 0.5 else AMETH[3]) if far else (AMETH[3] if f < 0.5 else AMETH[4])
        else:
            pix[(x, y)] = AMETH[5] if not far else AMETH[4]
    part(icon, hollow, AMETH[4], pix)
    inner = {(x, y) for (x, y) in rind if ((x + 0.5 - 16) / 11.5) ** 2 + ((y + 0.5 - 16) / 10) ** 2 <= 1} - hollow
    paint(icon, inner, lambda x, y: "e8e4ee" if x + y > 32 else ROCK[3])
    _glint(icon, [(19, 18), (14, 21), (22, 13)])
    icon.sparkle(27, 4)
    return icon


@item("amethyst_5")
def amethyst_5():
    # A perfect amethyst: one tall double-ended crystal standing in a gold
    # cradle, violet light all round.
    icon = Icon()
    pix = {}
    for y in range(2, 27):
        k = min(y - 2, 26 - y)
        half = min(4.0, 0.5 + k * 0.75)
        for x in range(int(16 - half), int(math.ceil(16 + half))):
            f = (x + 0.5 - (16 - half)) / (2 * half)
            if k < 5:
                pix[(x, y)] = AMETH[1] if f < 0.5 and y < 15 else AMETH[3] if f < 0.5 else AMETH[4] if y < 15 else AMETH[5]
            else:
                pix[(x, y)] = AMETH[2] if f < 0.2 else AMETH[0] if f < 0.35 else AMETH[2] if f < 0.55 else AMETH[3] if f < 0.85 else AMETH[5]
    part(icon, set(pix), AMETH[3], pix)
    cradle = {(x, y) for y in range(24, 28) for x in range(11 + (y - 24) // 2, 21 - (y - 24) // 2)}
    cradle |= {(x, y) for y in range(19, 24) for x in (10, 11, 20, 21) if not (y == 19 and x in (10, 21))}
    cradle |= {(14, 28), (15, 28), (16, 28), (17, 28), (13, 29), (14, 29), (15, 29), (16, 29), (17, 29), (18, 29)}
    part(icon, cradle, GOLD[2], lambda x, y: GOLD[0] if (x in (10, 11) and y < 22) or (y == 24 and x < 15) else GOLD[1] if x < 15
         else GOLD[2] if x < 19 and y < 27 else GOLD[3])
    _halo(icon, [(8, 9), (24, 10), (6, 17), (26, 17), (16, 0)], "e4b4ff")
    icon.sparkle(25, 5)
    return icon


# ---------------------------------------------------------------- diamond

@item("diamond_1")
def diamond_1():
    # A chipped diamond: a small broken crystal, a lit top face, a pale
    # blue side and a shaded underside.
    icon = Icon()
    _shard(icon, DIAM, [(11, 14), (15, 10), (21, 12), (22, 18), (17, 22), (11, 19)],
           [(11, 14), (15, 10), (21, 12), (16, 15)], [(11, 14), (16, 15), (16, 21), (11, 19)])
    _glint(icon, [(15, 11)])
    return icon


@item("diamond_2")
def diamond_2():
    # A flawed diamond: a small brilliant, faintly yellow, with a dark
    # fleck caught in its pavilion.
    icon = Icon()
    _cut(icon, ("fffff0", "fbf6dc", "ece4c0", "d4ca9e", "b4a87c", "887c58"), 16, 16, 7, 7, brilliant())
    paint(icon, [(17, 18)], "5a5040")
    return icon


@item("diamond_3")
def diamond_3():
    # A brilliant-cut diamond: a flat table and a crown above the girdle,
    # a deep pointed pavilion below, facets catching blue and white.
    icon = Icon()
    _cut(icon, DIAM, 16, 16.5, 10, 10, brilliant())
    icon.sparkle(25, 6)
    return icon


@item("diamond_4")
def diamond_4():
    # A flawless diamond: large, its facets split into blue and white
    # planes, rainbow fire at one edge, a sparkle.
    icon = Icon()
    _cut(icon, DIAM, 16, 16, 13, 13, brilliant())
    paint(icon, [(24, 13), (25, 13)], "ffb0c8")
    paint(icon, [(23, 15), (24, 15)], "b0f0c8")
    paint(icon, [(22, 17)], "b8c8ff")
    icon.sparkle(27, 3)
    return icon


@item("diamond_5")
def diamond_5():
    # A perfect diamond on a gold ring setting, light bursting from it in
    # four rays.
    icon = Icon()
    band = {(x, y) for y in range(32) for x in range(32)
            if ((x + 0.5 - 16) / 8) ** 2 + ((y + 0.5 - 25) / 4.5) ** 2 <= 1 and ((x + 0.5 - 16) / 5.5) ** 2 + ((y + 0.5 - 25) / 2.5) ** 2 > 1}
    part(icon, band, GOLD[2], lambda x, y: GOLD[3] if (y < 25 and abs(x - 15.5) < 5) else GOLD[1] if x < 14 else GOLD[2] if x < 20 else GOLD[3])
    _cut(icon, DIAM, 16, 12, 10, 9, brilliant())
    _halo(icon, [(16, 0), (2, 9), (29, 9), (16, 1)], "ffffff")
    _halo(icon, [(3, 9), (28, 9)], "d8eafa")
    icon.sparkle(27, 3)
    return icon


# ----------------------------------------------------------------- garnet

@item("garnet_1")
def garnet_1():
    # A chipped garnet: a dark red grain, half a rounded crystal.
    icon = Icon()
    pix = _cut(icon, GARN, 16, 17, 7, 7, dodeca())
    for (x, y) in list(pix):
        if y < 15 and x > 16:
            icon.colour.pop((x, y), None)
            icon.part.pop((x, y), None)
    paint(icon, [(x, 15) for x in range(17, 23)] + [(16, y) for y in range(11, 15)], GARN[1])
    return icon


@item("garnet_2")
def garnet_2():
    # A flawed garnet: a small round crystal, its faces dull and pitted.
    icon = Icon()
    _cut(icon, GARN, 16, 16, 7.5, 7.5, dodeca())
    paint(icon, [(13, 14), (18, 13), (17, 19), (14, 18)], GARN[5])
    return icon


@item("garnet_3")
def garnet_3():
    # A garnet: a round twelve-sided crystal, its diamond-shaped faces lit
    # one by one.
    icon = Icon()
    _cut(icon, GARN, 16, 16, 10.5, 10.5, dodeca())
    _glint(icon, [(14, 13), (14, 14)])
    icon.sparkle(25, 6)
    return icon


@item("garnet_4")
def garnet_4():
    # A flawless garnet: large, wine-dark, faces sharp, a sparkle.
    icon = Icon()
    _cut(icon, GARN, 16, 16, 13.5, 13.5, dodeca())
    _glint(icon, [(14, 12), (14, 13), (8, 10)])
    icon.sparkle(27, 3)
    return icon


@item("garnet_5")
def garnet_5():
    # A perfect garnet set in a gold rosette of petals, glowing warm red.
    icon = Icon()
    for i in range(8):
        a = i * math.pi / 4
        cx, cy = 16 + 10.5 * math.cos(a), 16 + 10.5 * math.sin(a)
        pet = {(x, y) for y in range(32) for x in range(32) if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= 9}
        part(icon, pet, GOLD[2], lambda x, y, cx=cx, cy=cy: GOLD[0] if (x - cx) + (y - cy) < -2.5 else GOLD[1] if (x - cx) + (y - cy) < 0 else GOLD[2] if (x - cx) + (y - cy) < 2 else GOLD[3])
    _cut(icon, GARN, 16, 16, 10, 10, dodeca())
    _glint(icon, [(14, 13), (14, 14)])
    icon.sparkle(28, 3, (255, 220, 200))
    return icon
