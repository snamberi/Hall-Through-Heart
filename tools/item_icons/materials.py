"""Raw materials: ores, coal, cores, ingots and logs, each drawn on its own."""
import math
import random

from icon_kit import Icon, ramp, hex_rgb, mix
from item_icons import item
from palette import COPPER, BRONZE, IRON, GOLD, SILVER, MITHRIL, ADAMANT, OBSIDIAN, HEART, VOID, EMBER, WHITE


def _c(v):
    return hex_rgb(v) if isinstance(v, str) else v


def _speckle(icon, pixels, colour, chance, seed):
    icon.scatter(pixels, _c(colour), chance, seed)


def _glow(icon, pts, colour):
    for (x, y) in pts:
        if (x, y) not in icon.colour:
            icon.put(x, y, _c(colour), part=False)
            icon.no_outline.add((x, y))


def _blob(icon, cx, cy, r, colour, light=None):
    p = icon.ellipse((cx - r, cy - r, cx + r, cy + r), ramp(colour))
    if light:
        icon.dots([(cx - max(r - 1, 0), cy - max(r - 1, 0))], _c(light))
    return p


# ======================================================================= ores
#
# A rock is cut into facets round a flat top: each side facet is lit by
# where it faces (upper left bright, lower right deep), so the chunk reads
# as solid stone; the mineral then sits in or breaks out of it.

def _ring(cx, cy, rx, ry, n, seed, jitter=0.16, turn=0.0):
    r = random.Random(seed)
    pts = []
    for k in range(n):
        a = turn + k / n * math.tau
        j = 1.0 + r.uniform(-jitter, jitter * 0.6)
        pts.append((cx + math.cos(a) * rx * j, cy + math.sin(a) * ry * j))
    return pts


def _rock(icon, colour, cx=16, cy=17, rx=12, ry=10, n=8, seed=1, top=0.5, lift=-2, jitter=0.16):
    """A faceted chunk: side facets lit by the way they face, a flat top
    face, a bright edge along the top's upper left. Returns its pixels."""
    t = ramp(colour)
    outer = _ring(cx, cy, rx, ry, n, seed, jitter)
    inner = [(cx + (x - cx) * top, cy + lift + (y - cy) * top) for (x, y) in outer]
    pixels = set()
    for k in range(n):
        a, b = outer[k], outer[(k + 1) % n]
        mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy
        d = math.hypot(mx, my) or 1.0
        lit = -(mx / d * 0.55 + my / d * 0.85)
        tone = 0 if lit > 0.75 else 1 if lit > 0.3 else 2 if lit > -0.2 else 3 if lit > -0.65 else 4
        pixels |= icon.poly([a, b, inner[(k + 1) % n], inner[k]], [t[tone]] * 5, flat=True, rim=False)
    face = icon.poly(inner, [t[1]] * 5, flat=True, rim=False)
    pixels |= face
    for (x, y) in face:
        if (x - 1, y) not in face or (x, y - 1) not in face:
            if (x - y) < (cx - cy) + 2:
                icon.colour[(x, y)] = t[0]
    return pixels


def _nugget(icon, x, y, r, colour):
    """A small lump of metal: lit top left, a white glint."""
    t = ramp(colour)
    icon.ellipse((x - r, y - r, x + r, y + r), t)
    icon.dots([(x - r + 1, y - r + 1)], WHITE)


def _shard(icon, base, tip, w, colour):
    """A crystal breaking out of the rock: two faces, light and dark."""
    t = ramp(colour)
    (x0, y0), (x1, y1) = base, tip
    nx, ny = -(y1 - y0), x1 - x0
    n = math.hypot(nx, ny) or 1
    nx, ny = nx / n * w, ny / n * w
    icon.poly([(x0 + nx, y0 + ny), (x1, y1), (x0, y0)], [t[1]] * 5, flat=True, rim=False)
    icon.poly([(x0 - nx, y0 - ny), (x1, y1), (x0, y0)], [t[3]] * 5, flat=True, rim=False)
    icon.dots([(round((x0 * 2 + x1) / 3 + nx * 0.3), round((y0 * 2 + y1) / 3 + ny * 0.3))], WHITE)


@item("stone")
def stone():
    # A plain grey stone chunk, cleanly faceted, a hairline crack and a
    # fleck of pale quartz.
    icon = Icon()
    t = ramp("9a98a0")
    p = _rock(icon, "9a98a0", rx=12, ry=10, seed=2)
    icon.dots([(12, 19), (13, 20), (13, 21), (14, 22)], t[4])
    icon.dots([(20, 12), (21, 12)], (226, 224, 232))
    return icon


@item("copper_ore")
def copper_ore():
    # Brown-grey rock with green malachite stains and raw copper nuggets
    # glinting orange.
    icon = Icon()
    p = _rock(icon, "7e706a", seed=3)
    for (x, y) in ((8, 20), (9, 21), (10, 21), (22, 22), (23, 21)):
        if (x, y) in p:
            icon.dots([(x, y)], (80, 168, 120))
    for (x, y, r) in ((13, 14, 2), (19, 17, 2), (10, 18, 1), (22, 12, 1)):
        _nugget(icon, x, y, r, COPPER)
    return icon


@item("tin_ore")
def tin_ore():
    # Dark grey rock full of little whitish tin crystals, each a bright
    # face and a dark side.
    icon = Icon()
    _rock(icon, "5e5c68", seed=4)
    for (x, y) in ((11, 13), (16, 11), (20, 14), (13, 18), (19, 20), (9, 20), (23, 17)):
        icon.dots([(x, y), (x + 1, y)], (226, 232, 236))
        icon.dots([(x, y + 1), (x + 1, y + 1)], (140, 148, 160))
    return icon


@item("iron_ore")
def iron_ore():
    # Grey rock spotted with rust-orange iron, the spots in clusters.
    icon = Icon()
    _rock(icon, "807670", seed=5)
    for (x, y) in ((11, 13), (17, 12), (20, 17), (13, 19), (9, 17), (22, 21), (16, 22)):
        icon.dots([(x, y), (x + 1, y), (x, y + 1)], (204, 128, 84))
        icon.dots([(x + 1, y + 1)], (140, 70, 48))
    return icon


@item("silver_ore")
def silver_ore():
    # Blue-grey rock threaded with bright silver wire veins.
    icon = Icon()
    _rock(icon, "5e6070", seed=6)
    for pts in (((8, 20), (11, 17), (14, 15), (17, 13), (21, 12)), ((14, 15), (15, 19), (18, 22)), ((17, 13), (21, 16), (23, 19))):
        for a, b in zip(pts, pts[1:]):
            nn = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            icon.dots([(round(a[0] + (b[0] - a[0]) * i / nn), round(a[1] + (b[1] - a[1]) * i / nn)) for i in range(nn + 1)], hex_rgb(SILVER))
    icon.dots([(14, 15), (17, 13)], WHITE)
    return icon


@item("gold_ore")
def gold_ore():
    # Pale grey-white quartz rock with fat gold nuggets set in it.
    icon = Icon()
    _rock(icon, "c4beb4", seed=7)
    for (x, y, r) in ((13, 14, 3), (20, 19, 2), (10, 20, 1), (20, 12, 1)):
        _nugget(icon, x, y, r, GOLD)
    icon.sparkle(25, 7, (255, 240, 180))
    return icon


@item("mithril_ore")
def mithril_ore():
    # Slate rock with pale cyan mithril crystals breaking out of its top.
    icon = Icon()
    _rock(icon, "4a5664", cy=20, ry=9, seed=8)
    _shard(icon, (12, 18), (9, 6), 2.5, MITHRIL)
    _shard(icon, (17, 17), (19, 3), 3, MITHRIL)
    _shard(icon, (21, 19), (26, 10), 2, MITHRIL)
    return icon


@item("adamantite_ore")
def adamantite_ore():
    # Black rock split by jagged red adamantite shards.
    icon = Icon()
    _rock(icon, "3e3438", cy=20, ry=9, seed=9)
    _shard(icon, (11, 19), (7, 7), 2.5, ADAMANT)
    _shard(icon, (16, 17), (16, 3), 3, ADAMANT)
    _shard(icon, (21, 19), (27, 8), 2.5, ADAMANT)
    return icon


@item("obsidian_ore")
def obsidian_ore():
    # A chunk of black volcanic glass: few, large, sharp facets with a
    # violet sheen and a bright glassy glint.
    icon = Icon()
    _rock(icon, "3a3048", n=6, seed=10, top=0.45, jitter=0.22)
    icon.dots([(11, 11), (12, 11), (13, 10)], (210, 190, 250))
    icon.dots([(20, 21), (21, 20)], (130, 110, 180))
    return icon


@item("coal")
def coal():
    # Lumps of coal: a big faceted black chunk with a smaller one beside
    # it, their faces catching a dull blue-grey shine.
    icon = Icon()
    _rock(icon, "34343c", cx=23, cy=22, rx=6, ry=5, n=6, seed=12, top=0.45, lift=-1)
    _rock(icon, "34343c", cx=13, cy=16, rx=11, ry=10, n=7, seed=11, top=0.5, jitter=0.2)
    for (x, y) in ((10, 11), (11, 11), (16, 10), (8, 15), (24, 19)):
        icon.dots([(x, y)], (132, 140, 168))
    return icon


@item("ember_core")
def ember_core():
    # A fist-sized stone heart from an ember creature: cracked black crust,
    # orange fire glowing through the cracks.
    icon = Icon()
    t = ramp("4a3a3a")
    icon.ellipse((5, 5, 27, 27), t)
    hot = _c("ffb040")
    for line in ([(9, 12), (12, 14), (14, 13), (17, 16), (21, 15), (24, 18)], [(16, 7), (15, 10), (17, 16), (15, 20), (16, 25)], [(8, 20), (12, 19), (15, 20)]):
        for a, b in zip(line, line[1:]):
            n = max(abs(b[0] - a[0]), abs(b[1] - a[1]))
            for i in range(n + 1):
                icon.dots([(round(a[0] + (b[0] - a[0]) * i / n), round(a[1] + (b[1] - a[1]) * i / n))], hot)
    icon.dots([(17, 16), (16, 16), (17, 15)], (255, 240, 180))
    _glow(icon, [(16, 3), (29, 16), (3, 16)], EMBER)
    return icon


@item("magma_core")
def magma_core():
    # A molten heart: a ball of bright lava with plates of dark crust
    # floating on it, cracks of yellow between, a drip falling below.
    icon = Icon()
    icon.ellipse((5, 4, 27, 26), ramp("ff7a2a"))
    icon.poly([(16, 26), (19, 25), (17, 31), (15, 30)], ramp("ff5a2a"))
    for pts in (((7, 10), (12, 6), (16, 8), (14, 13), (8, 14)), ((18, 6), (24, 9), (25, 14), (19, 13)),
                ((7, 17), (13, 16), (15, 21), (10, 24)), ((18, 17), (25, 17), (23, 23), (17, 23))):
        icon.poly(list(pts), ramp("4a2018"))
    icon.dots([(16, 15), (15, 15), (16, 14)], (255, 240, 170))
    _glow(icon, [(3, 15), (29, 15), (16, 2)], "ffb040")
    return icon


# ===================================================================== ingots

def _box(x0, y0, x1, y1, dx=3, dy=4, taper=0):
    """The three faces of a bar: front x0..x1 by y0..y1, the top running
    back up and right by dx, dy (narrower by `taper` each end)."""
    top = [(x0 + taper, y0), (x1 - taper, y0), (x1 - taper + dx, y0 - dy), (x0 + taper + dx, y0 - dy)]
    front = [(x0, y1), (x0 + taper, y0), (x1 - taper, y0), (x1, y1)]
    side = [(x1 - taper, y0), (x1 - taper + dx, y0 - dy), (x1 + dx, y1 - dy), (x1, y1)]
    return top, front, side


def _bar(icon, top, front, side, colour, top_light=0.25):
    """A bar seen from above and in front: three faces, lit top, mid front,
    dark side."""
    base = _c(colour)
    t = ramp(colour)
    icon.poly(top, [mix(base, (255, 255, 255), top_light)] * 5, flat=True)
    icon.poly(front, [base] * 5, flat=True)
    icon.poly(side, [t[3]] * 5, flat=True)
    return t


@item("copper_ingot")
def copper_ingot():
    # A short cast copper bar with sloped ends and a round pour mark.
    icon = Icon()
    t = _bar(icon, *_box(5, 15, 23, 23, 4, 4, 2), COPPER)
    icon.dots([(16, 13), (17, 13), (17, 12)], t[3])
    icon.dots([(8, 17), (9, 17), (10, 17)], t[0])
    return icon


@item("bronze_ingot")
def bronze_ingot():
    # Two bronze bars stacked crosswise, dull golden brown.
    icon = Icon()
    _bar(icon, *_box(3, 20, 18, 26, 3, 3, 1), BRONZE)
    t = _bar(icon, *_box(10, 13, 25, 19, 3, 3, 1), BRONZE)
    icon.dots([(12, 15), (13, 15), (14, 15)], t[0])
    return icon


@item("iron_ingot")
def iron_ingot():
    # A plain grey iron bar with a smith's hammer stamp on top.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 0), IRON)
    icon.dots([(15, 12), (16, 12), (17, 12), (16, 13)], t[4])
    icon.dots([(6, 17), (7, 17), (8, 17), (9, 17)], t[0])
    return icon


@item("silver_ingot")
def silver_ingot():
    # A polished silver bar, bright with a long reflection and a crescent
    # moon stamp.
    icon = Icon()
    t = _bar(icon, *_box(5, 15, 24, 22, 4, 4, 1), SILVER, 0.1)
    icon.dots([(16, 12), (15, 13), (16, 14)], t[3])
    icon.dots([(x, 17) for x in range(7, 21)], WHITE)
    icon.sparkle(26, 9)
    return icon


@item("gold_ingot")
def gold_ingot():
    # A classic trapezoid gold bar, gleaming, stamped with a little crown.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 25, 24, 3, 5, 4), GOLD, 0.3)
    icon.dots([(14, 12), (16, 12), (18, 12), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13)], t[3])
    icon.dots([(x, 18) for x in range(8, 14)], (255, 250, 220))
    icon.sparkle(7, 8, (255, 240, 180))
    return icon


@item("mithril_ingot")
def mithril_ingot():
    # A slim pale mithril bar, so light it seems to glow, a rune line on top.
    icon = Icon()
    t = _bar(icon, *_box(4, 16, 24, 21, 4, 4, 1), MITHRIL, 0.25)
    icon.dots([(10, 14), (12, 13), (14, 14), (16, 13), (18, 14), (20, 13)], _c("4a8a9a"))
    _glow(icon, [(5, 13), (28, 12), (16, 24)], "c8f8ff")
    return icon


@item("adamantite_ingot")
def adamantite_ingot():
    # A heavy six-sided adamantite billet, red-black with hot red edges.
    icon = Icon()
    t = ramp(ADAMANT)
    icon.poly([(6, 12), (10, 8), (26, 8), (22, 12)], [mix(_c(ADAMANT), (255, 255, 255), 0.2)] * 5, flat=True)
    icon.poly([(6, 12), (22, 12), (22, 22), (6, 22)], [t[2]] * 5, flat=True)
    icon.poly([(22, 12), (26, 8), (26, 18), (22, 22)], [t[4]] * 5, flat=True)
    icon.poly([(6, 22), (22, 22), (20, 25), (8, 25)], [t[4]] * 5, flat=True)
    icon.dots([(x, 12) for x in range(6, 23)], (255, 200, 170))
    icon.dots([(9, 16), (10, 17), (18, 15)], t[3])
    return icon


@item("obsidian_ingot")
def obsidian_ingot():
    # A bar of black glass, glossy, a violet crack through it.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), OBSIDIAN, 0.2)
    icon.dots([(14, 15), (15, 17), (14, 19), (16, 20), (17, 22)], (170, 140, 230))
    icon.dots([(9, 13), (10, 13), (6, 17), (6, 18)], (200, 190, 230))
    return icon


@item("heartstone_ingot")
def heartstone_ingot():
    # A red heartstone bar with a heart raised on top that pulses with light.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), HEART, 0.2)
    icon.dots([(14, 12), (15, 12), (17, 12), (18, 12), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13), (15, 14), (16, 14), (17, 14)], (255, 180, 190))
    _glow(icon, [(16, 9), (15, 8), (17, 8)], "ff8a9a")
    return icon


@item("void_ingot")
def void_ingot():
    # A bar of void metal: deep violet-black with a slow swirl and stars
    # inside it, its edges fading into purple haze.
    icon = Icon()
    t = _bar(icon, *_box(4, 15, 24, 23, 4, 4, 1), "3a2a5a", 0.25)
    for a in range(0, 300, 30):
        x = round(15 + math.cos(math.radians(a)) * (2 + a / 90))
        y = round(19 + math.sin(math.radians(a)) * (1 + a / 200))
        icon.dots([(x, y)], _c(VOID))
    icon.dots([(9, 18), (21, 20), (18, 12)], WHITE)
    _glow(icon, [(4, 14), (29, 22), (13, 25)], "b090ff")
    return icon


# ======================================================================= logs
#
# A log lies across the icon with its cut end toward the viewer on the
# right: the bark is shaded as a cylinder (lit along the top, dark along
# the bottom) with ridges running its length; the end shows the growth
# rings round a dark pith, the bark a dark rim round them.

def _part(icon, pixels, colour_of):
    icon.parts += 1
    for p in pixels:
        if 0 <= p[0] < 32 and 0 <= p[1] < 32:
            icon.colour[p] = colour_of(p)
            icon.part[p] = icon.parts


def _log(icon, bark, x0, x1, cy, r, seed, ridge=0.35):
    """The bark of a log from x0 (its far end) to x1 (the cut end's
    centre), r its half-height."""
    t = ramp(bark)
    back = max(2, round(r * 0.45))
    body = {(x, y) for y in range(cy - r, cy + r + 1) for x in range(x0, x1 + 1)}
    body |= {(x, y) for y in range(cy - r, cy + r + 1) for x in range(x0 - back, x0)
             if ((x - x0) / back) ** 2 + ((y - cy) / (r + 0.5)) ** 2 <= 1}
    rng = random.Random(seed)
    grooves = set()
    for y in range(cy - r + 2, cy + r):
        x = x0 - back + rng.randint(0, 4)
        while x < x1:
            run = rng.randint(3, 7)
            if rng.random() < ridge:
                grooves |= {(xx, y) for xx in range(x, min(x + run, x1))}
            x += run + rng.randint(1, 3)

    def colour(p):
        x, y = p
        v = (y - (cy - r)) / (2 * r)
        k = 0 if v < 0.1 else 1 if v < 0.32 else 2 if v < 0.66 else 3 if v < 0.86 else 4
        if p in grooves:
            k = min(4, k + 1)
        if x < x0 and ((x - 1, y) not in body):
            k = min(4, k + 1)
        return t[k]
    _part(icon, body, colour)
    return body


def _end(icon, cx, cy, r, face, ring, bark, pith=None, crack=True):
    """The cut end: an upright oval of pale wood with rings and a bark rim."""
    rx = max(3, round(r * 0.6))
    f, rg, b = ramp(face), hex_rgb(ring) if isinstance(ring, str) else ring, ramp(bark)
    pts = {(x, y) for y in range(cy - r, cy + r + 1) for x in range(cx - rx, cx + rx + 1)
           if ((x - cx) / (rx + 0.5)) ** 2 + ((y - cy) / (r + 0.5)) ** 2 <= 1}

    def colour(p):
        x, y = p
        d = math.hypot((x - cx) / (rx + 0.5), (y - cy) / (r + 0.5))
        if d > 0.86:
            return b[3]
        if d < 0.14:
            return hex_rgb(pith) if pith else rg
        if crack and x == cx + 1 and y > cy and d < 0.8:
            return rg
        band = int(d * r / 1.15)
        base = f[1] if (x - cx) + (y - cy) < 0 else f[2]
        return rg if band % 2 == 1 else base
    _part(icon, pts, colour)
    return pts


@item("oak_wood")
def oak_wood():
    # An oak log: thick ridged brown bark, a cream end with brown rings
    # and a split, the stub of a cut branch on top.
    icon = Icon()
    _log(icon, "7a5434", 6, 23, 17, 7, 1)
    icon.ellipse((9, 7, 14, 11), ramp("6a4428"))
    icon.ellipse((10, 7, 13, 9), ramp("d8b078"))
    _end(icon, 23, 17, 7, "e0bc80", "a87a48", "6a4428")
    return icon


@item("pine_wood")
def pine_wood():
    # Two slim pine logs, one on the other: grey-red flaky bark, pale
    # yellow ends with close rings, a bead of amber resin.
    icon = Icon()
    _log(icon, "6a4a3a", 4, 20, 22, 5, 2, ridge=0.5)
    _end(icon, 20, 22, 5, "ecd498", "c8a060", "4a3428", crack=False)
    _log(icon, "6a4a3a", 9, 25, 12, 5, 3, ridge=0.5)
    _end(icon, 25, 12, 5, "ecd498", "c8a060", "4a3428", crack=False)
    icon.ellipse((12, 16, 15, 19), ramp("f0a830"))
    icon.dots([(13, 17)], WHITE)
    return icon


@item("ancient_wood")
def ancient_wood():
    # A great dark log from an ancient tree, so many rings they blur, moss
    # over its back and two pale mushrooms growing from it.
    icon = Icon()
    _log(icon, "4a3a2e", 5, 21, 18, 9, 4, ridge=0.45)
    moss = icon.poly([(3, 15), (6, 10), (12, 9), (19, 9), (20, 12), (14, 13), (8, 14), (4, 18)], ramp("6a9a3a"))
    icon.scatter(moss, hex_rgb("8ab858"), 0.3, 2)
    _end(icon, 21, 18, 9, "b89060", "8a6a40", "3a2a20")
    for (x, y) in ((9, 9), (14, 8)):
        icon.rect((x, y, x + 1, y + 2), ramp("e8dcc0"))
        icon.ellipse((x - 2, y - 3, x + 3, y), ramp("d8a070"))
    return icon


@item("heartwood")
def heartwood():
    # Heartwood: deep red-brown bark, and in the cut end red rings round a
    # glowing crimson heart.
    icon = Icon()
    _log(icon, "5a3028", 6, 23, 17, 7, 5)
    for (x, y) in ((9, 14), (13, 19), (17, 15)):
        icon.dots([(x, y), (x + 1, y)], (170, 50, 64))
    _end(icon, 23, 17, 7, "d07070", "8a2838", "4a2420", pith="ff9aa8")
    _glow(icon, [(30, 12), (30, 22), (23, 8)], "ff8a9a")
    return icon


@item("spiritwood")
def spiritwood():
    # Spiritwood: smooth pale grey-green bark, an end of teal rings that
    # glow, a small wisp drifting off it.
    icon = Icon()
    _log(icon, "7a9890", 6, 23, 17, 7, 6, ridge=0.15)
    for (x, y) in ((10, 13), (15, 20), (19, 14)):
        icon.dots([(x, y), (x + 1, y)], (200, 236, 226))
    _end(icon, 23, 17, 7, "e0f6ee", "7ac8c0", "4a6a66", pith="c8fff0", crack=False)
    _glow(icon, [(15, 6), (16, 5), (13, 4), (18, 3)], "c8fff0")
    return icon
