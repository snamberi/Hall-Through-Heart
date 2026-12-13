"""Raw food: meats, fish, eggs, milk, cheese and berries, each drawn by
hand (hand.py). Fish swim to the right: a dark back, a lit upper flank, a
pale belly, fins behind the body, an eye and a gill line."""
import math

from icon_kit import Icon
from item_icons import item
from hand import H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps

# shine, lit, shade, dark
RAW = ("ffa8a8", "e04a52", "b02838", "701428")
DARKRAW = ("d87878", "a0303a", "781a2c", "4c0c1c")
PINK = ("ffe4e2", "f6b0ae", "d6827e", "9a4e58")
FAT = ("fffcf6", "f6e8dc", "dcc6b4", "b49a88")
BONE4 = ("fffaf0", "eee4cc", "c8b896", "8e7c60")


def _marble(icon, pix, lines, colour="f8e0dc"):
    for path in lines:
        for a, b in zip(path, path[1:]):
            paint(icon, [p for p in line(a, b) if p in pix], colour)


def _fat_rim(icon, pix, side=("l", "t")):
    """A rim of fat round a cut of meat: the outer pixel on the named
    sides, lit where it faces the light."""
    rim = set()
    for (x, y) in pix:
        if ("l" in side and (x - 1, y) not in pix) or ("t" in side and (x, y - 1) not in pix) or \
           ("r" in side and (x + 1, y) not in pix) or ("b" in side and (x, y + 1) not in pix):
            rim.add((x, y))
    paint(icon, rim, lambda x, y: FAT[0] if ((x - 1, y) not in pix or (x, y - 1) not in pix) and x + y < 30 else FAT[2])
    return rim


# ================================================================ meats

@item("beef")
def beef():
    # A thick raw beef steak: deep red, white marbling, a rim of fat.
    icon = Icon()
    pix = poly([(4, 12), (10, 5), (22, 4), (28, 10), (27, 21), (20, 27), (9, 26), (4, 20)])
    part(icon, pix, RAW[2], dome(RAW, 12, 10, 14, 12, hi=0.8, mid=0.05, lo=-0.55))
    _marble(icon, pix, [((8, 11), (12, 13), (16, 11), (20, 14)), ((10, 19), (14, 17), (18, 20), (23, 18)), ((19, 8), (23, 10), (25, 15))])
    _fat_rim(icon, pix, ("t", "r"))
    paint(icon, [(x + 1, y) for (x, y) in pix if (x, y - 1) not in pix and (x + 1, y) in pix and y < 8], FAT[1])
    return icon


@item("pork")
def pork():
    # A pink pork chop with a curved bone along its edge.
    icon = Icon()
    pix = poly([(4, 15), (8, 7), (17, 4), (25, 7), (27, 15), (21, 24), (12, 28), (6, 24)])
    part(icon, pix, PINK[2], dome(PINK, 12, 10, 13, 12, hi=0.75, mid=0.05, lo=-0.55))
    _fat_rim(icon, pix, ("t", "l"))
    tube(icon, bezier((24, 9), (28, 17), (20, 25), 30), 1.8, 1.4, BONE4)
    paint(icon, [(14, 14), (15, 15), (16, 15)], "fff0ee")
    return icon


@item("mutton")
def mutton():
    # A leg of mutton: a rosy rounded joint narrowing to a bare bone end.
    icon = Icon()
    tube(icon, [(18 + i * 0.5, 13 - i * 0.5) for i in range(17)], 1.5, 1.5, BONE4)
    blob(icon, BONE4[2], 26.5, 4.5, 2.2, BONE4)
    blob(icon, BONE4[2], 28, 6.5, 1.8, BONE4)
    joint = ell(12, 19, 9.5, 9) | poly([(15, 11), (20, 13), (22, 17), (17, 19)])
    part(icon, joint, "d86a6a", dome(("ffc0bc", "ec8a88", "c85a62", "8a3040"), 9, 15, 9.5, 9, hi=0.75, mid=0.05, lo=-0.5))
    _fat_rim(icon, joint, ("t", "l"))
    return icon


@item("goat_meat")
def goat_meat():
    # A rack of goat ribs: dark red meat with pale bones fanning out.
    icon = Icon()
    for i, x0 in enumerate((7, 12, 17, 22)):
        tube(icon, [(x0 + (i - 1.5) * 0.25 * k, 17 - k) for k in range(13)], 1.3, 1.1, BONE4)
    block = {(x, y) for y in range(15, 28) for x in range(4, 28) if not (y == 27 and x in (4, 27))}
    part(icon, block, DARKRAW[2], lambda x, y: FAT[1] if y == 15 else DARKRAW[0] if (y < 18 and x < 18) else DARKRAW[1] if x < 20 else DARKRAW[2] if y < 26 else DARKRAW[3])
    _marble(icon, block, [((6, 20), (11, 21), (16, 19)), ((14, 24), (19, 23), (24, 25))], "e8b0b0")
    return icon


@item("venison")
def venison():
    # A lean dark red venison loin, tied with string.
    icon = Icon()
    pts = [(5 + i * 0.55, 25 - i * 0.5) for i in range(40)]
    tube(icon, pts, 5.0, 4.6, DARKRAW)
    for k in (8, 17, 26, 34):
        cx, cy = pts[k]
        string = [(round(cx + d * 0.7), round(cy + d * 0.75)) for d in range(-5, 6)]
        paint(icon, string, lambda x, y: "f4ead8" if x + y < cx + cy else "c8b898")
    return icon


@item("bear_meat")
def bear_meat():
    # A huge dark slab of bear meat with a strip of shaggy fur still on.
    icon = Icon()
    slab = poly([(3, 12), (8, 8), (25, 8), (29, 13), (28, 25), (21, 29), (8, 28), (3, 23)])
    part(icon, slab, DARKRAW[2], dome(DARKRAW, 11, 12, 14, 12, hi=0.8, mid=0.05, lo=-0.5))
    _marble(icon, slab, [((7, 17), (12, 15), (18, 18), (24, 16)), ((9, 23), (15, 22), (21, 25))], "c88888")
    lumps(icon, [(5, 8), (9, 6), (13, 7), (17, 6), (21, 7), (25, 6), (28, 9)], 2.6, ("9a7058", "6e4c3a", "52382a", "36241a"), squash=0.8)
    return icon


@item("chicken_meat")
def chicken_meat():
    # A raw chicken drumstick: pale pink skin, a knob of bone.
    icon = Icon()
    tube(icon, [(17 + i * 0.5, 15 - i * 0.5) for i in range(14)], 1.4, 1.4, BONE4)
    blob(icon, BONE4[2], 24.5, 6, 2.2, BONE4)
    blob(icon, BONE4[2], 26, 8, 2.0, BONE4)
    leg = ell(12, 20, 8.5, 8) | poly([(14, 13), (19, 15), (18, 19), (14, 19)])
    part(icon, leg, PINK[2], dome(PINK, 9, 16, 8.5, 8, hi=0.72, mid=0.05, lo=-0.5))
    for (x, y) in ((8, 18), (11, 22), (14, 17), (10, 25), (15, 23)):
        paint(icon, [(x, y)], "e09a9a")
    return icon


@item("pheasant_meat")
def pheasant_meat():
    # A small plucked pheasant: a pale pink round body, legs tied up.
    icon = Icon()
    for side in (-1, 1):
        tube(icon, [(16 + side * (3 + i * 0.35), 22 + i * 0.6) for i in range(8)], 1.4, 1.1, PINK)
    knob = {(13, 27), (14, 27), (18, 27), (19, 27)}
    part(icon, knob, BONE4[2], lambda x, y: BONE4[1])
    string = {(14, 25), (15, 25), (16, 25), (17, 25), (18, 25)}
    part(icon, string, "c8b898", lambda x, y: "f4ead8" if x < 16 else "c8b898")
    neck = tube(icon, bezier((9, 13), (6, 10), (6, 6), 12), 2.0, 1.6, PINK)
    body = ell(16, 16, 10, 8)
    part(icon, body, PINK[2], dome(PINK, 12, 12, 10, 8, hi=0.72, mid=0.05, lo=-0.5))
    for (x, y) in ((11, 14), (15, 13), (19, 15), (13, 18), (18, 19), (22, 17)):
        paint(icon, [(x, y)], "e09a9a")
    return icon


@item("hare_meat")
def hare_meat():
    # A hare's hind leg: a long pale haunch with the foot bone showing.
    icon = Icon()
    tube(icon, [(20 + i * 0.5, 12 - i * 0.5) for i in range(14)], 1.2, 1.0, BONE4)
    blob(icon, BONE4[2], 27, 5, 1.8, BONE4)
    tube(icon, bezier((6, 26), (8, 16), (21, 12), 30), 5.0, 2.2, ("ffd0cc", "eca0a0", "c87478", "8e4a52"))
    return icon


@item("lizard_meat")
def lizard_meat():
    # A cut length of lizard tail: pale meat in the cut end, scaly gold-green
    # skin round it.
    icon = Icon()
    cols = ("e8e890", "b8c050", "8a9a38", "5a6a24")
    pts = [(4 + i * 0.5, 26 - i * 0.45) for i in range(36)]
    tube(icon, pts, 3.4, 4.4, cols, ring=lambda i, n, c: cols[3] if i % 3 == 0 and c in (cols[1], cols[2]) else None)
    end = ell(22.5, 9.5, 3.4, 4.2)
    part(icon, end, "f0a8a0", lambda x, y: "ffd8d0" if x + y < 31 else "f0a8a0" if x + y < 34 else "c87070")
    paint(icon, [(x, y) for (x, y) in end if math.hypot(x + 0.5 - 22.5, y + 0.5 - 9.5) > 2.9], cols[1])
    return icon


@item("crab_meat")
def crab_meat():
    # A cracked red crab claw with white meat bulging from it.
    icon = Icon()
    cols = ("ffb090", "f06a40", "c04a28", "8a2a18")
    tube(icon, bezier((14, 15), (20, 5), (28, 4), 20), 3.0, 1.0, cols)
    tube(icon, bezier((17, 18), (25, 14), (29, 9), 20), 2.6, 0.8, cols)
    claw = ell(13, 18, 7, 6.5)
    part(icon, claw, cols[2], dome(cols, 11, 15, 7, 6.5, hi=0.7, mid=0.05, lo=-0.5))
    meat = ell(6.5, 25, 4, 3.6)
    part(icon, meat, "e8e4e0", lambda x, y: "ffffff" if x + y < 29 else "f0ece8" if x + y < 33 else "c8c0bc")
    paint(icon, [(9, 21), (10, 22), (11, 21)], cols[3])
    return icon


# ================================================================== fish

def _fish(icon, x0, x1, cy, h, cols, fin, front=0.6, tail=4, dorsal=None, lower=None, pattern=None, eye=True):
    """A fish swimming right from its tail at x0 to its nose at x1, h
    pixels half-height at its fullest. cols = (back, lit flank, flank,
    belly, belly shade); fin = (lit, dark). dorsal/lower = (from, to,
    height) along the body as fractions; pattern(x, y, v, colour)."""
    L = x1 - x0

    def half(x):
        t = (x - x0) / L
        k = 0.3 + 0.7 * t / front if t < front else math.sqrt(max(0.0, (1 - t) / (1 - front)))
        return h * k

    finp = {}
    for i in range(1, tail + 1):
        hh = 1.2 + i * 0.95
        for y in range(int(cy - hh - 1), int(cy + hh + 2)):
            d = abs(y + 0.5 - cy)
            if d <= hh and d >= i * 0.55 - 0.6:
                finp[(x0 - i, y)] = fin[0] if y < cy else fin[1]
    for spec, up in ((dorsal, -1), (lower, 1)):
        if not spec:
            continue
        a, b, fh = spec
        xa, xb = int(x0 + a * L), int(x0 + b * L)
        for x in range(xa, xb + 1):
            f = (x - xa) / max(xb - xa, 1)
            hgt = fh * math.sin(math.pi * min(1, f * 1.3))
            for j in range(1, int(round(hgt)) + 1):
                y = int(round(cy + up * (half(x) + j - 0.5)))
                finp[(x, y)] = fin[0] if (up < 0 and j < hgt - 0.5) else fin[1]
    part(icon, set(finp), fin[1], finp)
    body = {}
    for x in range(x0, x1 + 1):
        hf = half(x)
        for y in range(int(cy - hf), int(cy + hf) + 1):
            if abs(y + 0.5 - cy) <= hf + 0.3:
                v = (y + 0.5 - cy) / max(hf, 0.6)
                c = cols[0] if v < -0.55 else cols[1] if v < -0.12 else cols[2] if v < 0.38 else cols[3] if v < 0.78 else cols[4]
                if pattern:
                    c = pattern(x, y, v, c) or c
                body[(x, y)] = c
    part(icon, body, cols[2], body)
    gx = int(x1 - h * 1.15)
    paint(icon, [(gx, y) for y in range(int(cy - half(gx) * 0.5), int(cy + half(gx) * 0.6) + 1)], cols[4])
    if eye:
        ex, ey = int(x1 - max(2, h * 0.6)), int(cy - h * 0.25)
        icon.colour[(ex, ey)] = H("f4f4f0")
        icon.colour[(ex + 1, ey)] = H("1a1a22")
        if h >= 6:
            icon.colour[(ex, ey + 1)] = H("c8c8c4")
            icon.colour[(ex + 1, ey + 1)] = H("1a1a22")
    return body


@item("minnow")
def minnow():
    # A small silver minnow with a dark stripe down its side.
    icon = Icon()
    _fish(icon, 8, 26, 16, 4.2, ("6e7a8a", "e8eef6", "b8c4d0", "eef2f8", "a0aab8"), ("c8d0dc", "8a96a8"),
          dorsal=(0.4, 0.6, 2), pattern=lambda x, y, v, c: "4a5464" if -0.2 < v < 0.2 else None)
    return icon


@item("perch")
def perch():
    # A perch: green-gold with dark vertical bars, a spiny back fin and red
    # lower fins.
    icon = Icon()

    def bars(x, y, v, c):
        if v < 0.5 and (x - 7) % 4 == 0:
            return "3e5a24"
    _fish(icon, 7, 27, 16, 7.5, ("4e7a2e", "c8d860", "8aae40", "e8e8a8", "b8b878"), ("f06040", "a83020"),
          tail=4, dorsal=(0.2, 0.62, 4), lower=(0.45, 0.65, 3), pattern=bars)
    return icon


@item("trout")
def trout():
    # A trout: silvery pink side with a rosy stripe, speckled with black.
    icon = Icon()

    def speck(x, y, v, c):
        if -0.15 < v < 0.25:
            return "f08a90"
        if v < 0.4 and (((x * 73856093) ^ (y * 19349663)) >> 2) % 7 == 0:
            return "2a2a30"
    _fish(icon, 5, 28, 16, 6, ("6a7a70", "eef0ec", "d4d0cc", "f6f2ee", "bcb4ae"), ("c8c4bc", "8a847c"),
          dorsal=(0.38, 0.6, 3), lower=(0.55, 0.7, 2), pattern=speck)
    return icon


@item("pike")
def pike():
    # A long pike: olive green with rows of pale spots, a flat toothy snout,
    # its fins set far back.
    icon = Icon()

    def spots(x, y, v, c):
        if v < 0.4 and (x + (2 if v < 0 else 0)) % 4 == 0 and abs(v) > 0.15:
            return "e8f0b8"
    _fish(icon, 4, 29, 16, 4.6, ("3e5a2a", "a8c070", "7a9a4a", "e0e8b8", "a8b080"), ("8aa050", "4e6a2e"),
          front=0.4, dorsal=(0.12, 0.28, 3), lower=(0.12, 0.25, 2), pattern=spots)
    teeth = {(29, 17), (30, 17), (28, 18)}
    for p in teeth:
        part(icon, {p}, "e8e8e0", "f4f4ec")
    return icon


@item("salmon")
def salmon():
    # A salmon: a deep body, silver-pink with a darker back, a hooked jaw.
    icon = Icon()
    _fish(icon, 5, 27, 16, 7.6, ("5a6a7a", "f6d8d0", "e8a8a0", "f8ecea", "c4a8a4"), ("a8b0bc", "6a7484"),
          dorsal=(0.35, 0.55, 4), lower=(0.55, 0.7, 2),
          pattern=lambda x, y, v, c: "3a4a5a" if v < -0.55 and (x * 7 + y * 3) % 6 == 0 else None)
    jaw = {(27, 18), (28, 18), (28, 19), (27, 19)}
    part(icon, jaw, "c4a8a4", lambda x, y: "e8a8a0" if y == 18 else "a07a78")
    return icon


@item("eel")
def eel():
    # An eel coiled in an S: long, dark olive, a pale belly, a little face.
    icon = Icon()
    cols = ("8a9a5a", "5a6a3a", "3e4a28", "2a321c")
    pts = bezier((4, 26), (2, 14), (14, 16), 30) + bezier((14, 16), (26, 18), (26, 6), 30)[1:]
    tube(icon, pts, 1.4, 2.6, cols, ring=lambda i, n, c: "c8c890" if c == cols[3] else None)
    icon.colour[(26, 6)] = H("f4f4f0")
    icon.colour[(27, 6)] = H("1a1a22")
    return icon


@item("catfish")
def catfish():
    # A whiskered catfish: brown, a wide flat head with long barbels.
    icon = Icon()
    _fish(icon, 5, 27, 16, 6.5, ("4a3a2a", "a88a68", "7e6648", "d8c8a8", "a8987a"), ("8a7456", "5a4a36"),
          front=0.75, dorsal=(0.45, 0.6, 3), lower=(0.35, 0.6, 2))
    barb = set(line((27, 18), (30, 22))) | set(line((26, 18), (25, 23))) | set(line((27, 15), (30, 12)))
    part(icon, barb, "4a3a2a", lambda x, y: "6a5a44")
    return icon


@item("glowfin")
def glowfin():
    # A deep blue fish whose fins and side spots glow pale cyan.
    icon = Icon()

    def spots(x, y, v, c):
        if abs(v) < 0.45 and (x % 4 == 1) and (y % 3 == (x // 4) % 3):
            return "a8fff4"
    _fish(icon, 6, 27, 16, 7, ("1a2a68", "4a7ad8", "2e54b0", "5a8ae0", "2a4090"), ("c8fff8", "6ae8e8"),
          dorsal=(0.3, 0.6, 5), lower=(0.5, 0.7, 3), pattern=spots)
    for p in ((3, 10), (2, 22), (17, 5), (19, 27)):
        if p not in icon.colour:
            icon.put(*p, H("a8fff4"), part=False)
            icon.no_outline.add(p)
    return icon


@item("golden_carp")
def golden_carp():
    # A golden carp: glowing gold scales in rows, long trailing fins.
    icon = Icon()

    def scales(x, y, v, c):
        if abs(v) < 0.75 and (x + (y % 2) * 2) % 4 == 0:
            return {"fff0a0": "f0c040", "f6c848": "c89020", "e0a028": "a87018"}.get(c, c)
    _fish(icon, 9, 27, 15, 7, ("c88a20", "fff0a0", "f6c848", "ffe8a0", "e0a028"), ("ffe0a0", "e8a040"),
          tail=7, dorsal=(0.3, 0.7, 4), lower=(0.55, 0.75, 4), pattern=scales)
    icon.sparkle(27, 4)
    return icon


# ------------------------------------------------- rare fish of the journal

@item("rain_loach")
def rain_loach():
    # A long, slim grey-blue loach with a dark dotted line and little
    # whiskers, a raindrop beside it.
    icon = Icon()

    def dots(x, y, v, c):
        if abs(v) < 0.2 and x % 3 == 0:
            return "3a4a5a"
    _fish(icon, 5, 27, 17, 3.6, ("4a5e70", "c8dce8", "8aa8b8", "dce8f0", "7a90a0"), ("a8c0d0", "6a8294"),
          front=0.7, dorsal=(0.45, 0.6, 2), pattern=dots)
    part(icon, set(line((27, 18), (29, 20))), "4a5e70", lambda x, y: "6a8294")
    drop = {(22, 3), (22, 4), (21, 5), (22, 5), (23, 5), (21, 6), (22, 6), (23, 6)}
    part(icon, drop, "5a8ab8", lambda x, y: "dcefff" if x == 21 else "8ab8e8")
    return icon


@item("rimefin")
def rimefin():
    # A pale ice-blue fish whose fins are white spikes of frost.
    icon = Icon()

    def frost(x, y, v, c):
        if v < -0.4 and (x + y) % 3 == 0:
            return "ffffff"
    _fish(icon, 6, 27, 16, 6.5, ("5a7a98", "e8f6fc", "b8d8ec", "f6fcff", "98b8d0"), ("ffffff", "a8d0e8"),
          dorsal=(0.2, 0.7, 5), lower=(0.4, 0.7, 3), tail=5, pattern=frost)
    return icon


@item("stormscale")
def stormscale():
    # A storm-blue fish with a zigzag of yellow lightning down its side.
    icon = Icon()

    def bolt(x, y, v, c):
        if abs(v - (0.25 if (x // 3) % 2 else -0.25)) < 0.2:
            return "ffe060"
    _fish(icon, 6, 27, 16, 7, ("1e2a5a", "7a90e0", "4a5ab8", "8a9ae8", "2e3a80"), ("a8b8f0", "4a5ab8"),
          dorsal=(0.3, 0.6, 4), lower=(0.5, 0.7, 2), pattern=bolt)
    return icon


@item("cinder_gar")
def cinder_gar():
    # A long gar with a toothy beak, ember red with glowing orange flecks.
    icon = Icon()

    def embers(x, y, v, c):
        if abs(v) < 0.5 and (((x * 73856093) ^ (y * 19349663)) >> 3) % 5 == 0:
            return "ffb040"
    _fish(icon, 3, 25, 16, 4.4, ("5a2014", "e87a48", "b8482a", "f0a070", "8a3420"), ("f08a40", "a83a20"),
          front=0.5, dorsal=(0.12, 0.25, 3), lower=(0.12, 0.22, 2), pattern=embers)
    beak = set(line((26, 16), (30, 16))) | set(line((26, 17), (29, 17)))
    part(icon, beak, "5a2014", lambda x, y: "e87a48" if y == 16 else "8a3420")
    return icon


@item("dawn_dace")
def dawn_dace():
    # A small dace, rosy pink above fading to gold beneath, like a sunrise.
    icon = Icon()
    _fish(icon, 8, 26, 16, 5, ("8a4a5a", "ffd0c8", "f0a0a0", "ffe8a8", "e0b070"), ("ffc0b0", "d08080"),
          dorsal=(0.4, 0.6, 3), lower=(0.55, 0.7, 2))
    for p in ((4, 6), (5, 5), (6, 6)):
        icon.put(*p, H("ffd8a0"), part=False)
        icon.no_outline.add(p)
    return icon


@item("sunfish")
def sunfish():
    # A round, deep-bodied sunfish: sea-green back and wavy blue cheek
    # lines, a bright orange breast and a dark spot behind the gill.
    icon = Icon()

    def spot(x, y, v, c):
        if 18 <= x <= 19 and -0.45 < v < -0.05:
            return "3a2a10"
        if v < 0.1 and x >= 20 and (x + y) % 3 == 0:
            return "7ae0f0"
    _fish(icon, 8, 25, 16, 9, ("2a5a5a", "8ad0a8", "4aa080", "f8a040", "c86a20"), ("a8e0b0", "3a8068"),
          front=0.5, tail=5, dorsal=(0.2, 0.75, 3), lower=(0.4, 0.75, 3), pattern=spot)
    return icon


@item("moonfish")
def moonfish():
    # A pale silver fish with a round glowing moon spot on its side.
    icon = Icon()

    def moon(x, y, v, c):
        if (x - 15) ** 2 + (y - 16) ** 2 <= 5:
            return "fffff0"
    _fish(icon, 6, 27, 16, 7, ("4a4e7a", "e8ecfa", "b8c0e0", "f4f6ff", "8890b8"), ("d8e0ff", "8890c8"),
          dorsal=(0.3, 0.6, 3), lower=(0.5, 0.7, 2), pattern=moon)
    for p in ((3, 5), (28, 4), (24, 28)):
        icon.put(*p, H("e8ecff"), part=False)
        icon.no_outline.add(p)
    return icon


@item("blood_koi")
def blood_koi():
    # A koi in deep red and white patches, long trailing fins.
    icon = Icon()

    def patches(x, y, v, c):
        if v < 0.6 and (x // 5 + (y + 1) // 5) % 2 == 0:
            return "f4ece8" if v < 0.2 else "d8ccc8"
    _fish(icon, 9, 27, 15, 6.5, ("7a1420", "f05060", "c82838", "f08890", "a01c2c"), ("f06070", "a01c2c"),
          tail=7, dorsal=(0.3, 0.7, 3), lower=(0.55, 0.75, 4), pattern=patches)
    return icon


@item("riverrunner")
def riverrunner():
    # A sleek, torpedo-shaped fish, blue-grey with a bright silver stripe.
    icon = Icon()
    _fish(icon, 4, 28, 16, 5, ("2e4a62", "b8d0e0", "7a9ab0", "e8f0f4", "8aa0b0"), ("8aa8c0", "4a6880"),
          front=0.55, dorsal=(0.4, 0.55, 3), lower=(0.6, 0.7, 2),
          pattern=lambda x, y, v, c: "f4fbff" if -0.1 < v < 0.12 else None)
    for x0 in (1, 3):
        icon.put(x0, 10 + x0, H("a8c8e0"), part=False)
        icon.no_outline.add((x0, 10 + x0))
    return icon


@item("bog_gulper")
def bog_gulper():
    # A muddy green fish that is mostly a huge open mouth.
    icon = Icon()

    def warts(x, y, v, c):
        if v < -0.2 and (x * 5 + y * 3) % 7 == 0:
            return "3a4420"
    _fish(icon, 6, 26, 16, 8, ("3a4420", "a8b060", "6a7a3a", "c8c890", "8a8a58"), ("8a9a4a", "4a5428"),
          front=0.8, tail=4, dorsal=(0.3, 0.55, 2), pattern=warts, eye=False)
    mouth = {(x, y) for x in range(23, 28) for y in range(15, 19) if (x - 27) ** 2 + (y - 16.5) ** 2 <= 6}
    part(icon, mouth, "3a1a14", lambda x, y: "6a2a20" if y < 17 else "3a1a14")
    icon.colour[(22, 11)] = H("f4f4c0")
    icon.colour[(23, 11)] = H("1a1a10")
    return icon


@item("blindfish")
def blindfish():
    # A ghost-pale cave fish, pinkish white, with no eyes at all.
    icon = Icon()
    _fish(icon, 6, 27, 16, 5.6, ("a89090", "fff8f6", "f0dcd8", "fffcfa", "d4bcb8"), ("f8e8e4", "c8aca8"),
          dorsal=(0.35, 0.6, 2), lower=(0.5, 0.7, 2), eye=False,
          pattern=lambda x, y, v, c: "e8a8a8" if 21 <= x <= 22 and abs(v) < 0.4 else None)
    return icon


@item("abyssal_angler")
def abyssal_angler():
    # A dark, toothy anglerfish with a little glowing lure on a stalk.
    icon = Icon()
    _fish(icon, 6, 25, 18, 7, ("12122a", "4a4a80", "2a2a58", "5a5a90", "1c1c3e"), ("4a4a80", "1c1c3e"),
          front=0.75, tail=4, dorsal=(0.5, 0.65, 2), lower=(0.5, 0.65, 2))
    stalk = set(line((22, 11), (24, 7))) | set(line((24, 7), (27, 6)))
    part(icon, stalk, "12122a", lambda x, y: "4a4a80")
    lure = {(28, 6), (29, 6), (28, 7), (29, 7)}
    part(icon, lure, "c8a020", lambda x, y: "fff8a0" if y == 6 else "f0d050")
    teeth = {(25, 19), (24, 20), (26, 20)}
    for t in teeth:
        part(icon, {t}, "e8e8e0", "f4f4ec")
    return icon


# ================================================================ dairy

@item("egg")
def egg():
    # A single brown hen's egg with a soft highlight.
    icon = Icon()
    pix = {(x, y) for y in range(32) for x in range(32)
           if ((x + 0.5 - 16) / (7.5 if y > 16 else 7.5 - (16 - y) * 0.12)) ** 2 + ((y + 0.5 - 17) / 11) ** 2 <= 1}
    part(icon, pix, "c89a6a", dome(("fff0dc", "e8c49a", "c89a6a", "9a6e48"), 13, 13, 7.5, 11, hi=0.75, mid=0.15, lo=-0.5))
    paint(icon, [(12, 10), (12, 11), (13, 9)], "ffffff")
    return icon


@item("milk")
def milk():
    # A stoneware jug of milk, white spilling at the lip, a handle.
    icon = Icon()
    handle = ell(24, 17, 5, 6) - ell(24, 17, 2.8, 3.6)
    handle = {(x, y) for (x, y) in handle if x >= 23}
    part(icon, handle, "6a7a90", lambda x, y: "a8b8cc" if y < 15 else "6a7a90" if y < 20 else "4a586c")
    jug = {(x, y) for y in range(8, 29) for x in range(32) if abs(x + 0.5 - 15) <= 8 - max(0, 13 - y) * 0.55 - max(0, y - 25) * 0.6}
    part(icon, jug, "7a8aa0", cyl(("e4ecf4", "a8b8cc", "7a8aa0", "4a586c"), 6, 23))
    band = {(x, y) for (x, y) in jug if y in (18, 19)}
    paint(icon, band, lambda x, y: "5a6a80" if y == 19 else "c8d4e0")
    milkp = {(x, y) for y in range(5, 9) for x in range(9, 22) if (y >= 7 or 11 <= x <= 19)}
    milkp |= {(7, 7), (8, 7), (7, 8), (6, 8), (5, 9), (6, 9), (5, 10)}
    part(icon, milkp, "e8e8f0", lambda x, y: "ffffff" if x < 15 or y < 7 else "dcdce8")
    return icon


@item("cheese")
def cheese():
    # A wedge of yellow cheese with holes, its rind darker.
    icon = Icon()
    face = poly([(3, 26), (26, 26), (26, 9)])
    rind_top = poly([(2, 25), (25, 8), (28, 9), (5, 26)]) - face
    rind_side = poly([(26, 9), (29, 10), (29, 26), (26, 27)]) - face
    part(icon, face, "f0c040", lambda x, y: "fff0a0" if y < 26 - (x - 3) * 0.2 and x > 14 and y < 18 else "ffe070" if y < 23 else "f0c040" if y < 26 else "c89028")
    part(icon, rind_top, "e0a030", lambda x, y: "fff4c0" if x < 18 else "f8d070")
    part(icon, rind_side, "c88a28", lambda x, y: "d89a38" if x < 28 else "a86a18")
    for (cx, cy, r) in ((15, 21, 1.8), (21, 18, 1.5), (23, 23, 1.2), (9, 24, 1.1), (18, 25, 0.9), (24, 13, 1.0)):
        hole = ell(cx, cy, r, r) & face
        paint(icon, hole, lambda x, y, cy=cy: "a87018" if y < cy else "e0b048")
    return icon


# ============================================================== berries

def _berry(icon, cx, cy, r, cols):
    blob(icon, cols[2], cx, cy, r, cols)


@item("wild_berries")
def wild_berries():
    # A sprig of red wild berries with two leaves.
    icon = Icon()
    stem = set(line((16, 2), (16, 8))) | set(line((16, 8), (11, 12))) | set(line((16, 8), (21, 12)))
    part(icon, stem, "5a7a2a", lambda x, y: "7a9a3a")
    for (cx, cy, d) in ((10, 6, -1), (22, 5, 1)):
        leaf = {(x, y) for (x, y) in ell(cx, cy, 4, 2.2)}
        part(icon, leaf, "4a8a2a", lambda x, y, cx=cx: "8ad050" if y < 5.5 + (0 if cx < 16 else -1) else "4a8a2a" if x < cx + 1 else "2e6020")
    cols = ("ffd0d0", "ff5060", "d02838", "8a1428")
    for (cx, cy) in ((11, 15), (17, 14), (22, 16), (8, 21), (14, 20), (20, 22), (11, 26), (17, 27), (24, 23)):
        _berry(icon, cx, cy, 3.1, cols)
    return icon


@item("thornberries")
def thornberries():
    # A thorny twig with dark purple berries clustered on it.
    icon = Icon()
    twig = [(3 + i * 0.6, 29 - i * 0.6) for i in range(42)]
    tube(icon, twig, 1.2, 0.8, ("a88a6a", "7a5e44", "5a4430", "3a2a1c"))
    for (x, y, dx, dy) in ((8, 23, -1, -1), (13, 19, 1, 1), (19, 13, -1, -1), (23, 10, 1, 1)):
        part(icon, {(x + dx, y + dy), (x + 2 * dx, y + 2 * dy)}, "5a4430", lambda xx, yy: "c8b8a0")
    cols = ("e8c0f0", "8a4aa8", "6a2a88", "3e1458")
    for (cx, cy) in ((9, 16), (13, 13), (11, 20), (16, 9), (20, 15), (17, 19), (22, 7), (25, 12)):
        _berry(icon, cx, cy, 2.7, cols)
    return icon


@item("frostberry")
def frostberry():
    # Pale blue frostberries rimed with frost on a silver stem.
    icon = Icon()
    stem = set(line((16, 1), (16, 9))) | set(line((16, 9), (10, 13))) | set(line((16, 9), (22, 13)))
    part(icon, stem, "a8b0c0", lambda x, y: "e8eef8" if x <= 16 else "a8b0c0")
    cols = ("ffffff", "b0dcf8", "7ab0e0", "4a78b8")
    for (cx, cy) in ((10, 16), (16, 14), (22, 16), (8, 22), (14, 21), (20, 22), (25, 21), (11, 27), (18, 27)):
        _berry(icon, cx, cy, 3.1, cols)
    for (x, y) in ((9, 15), (15, 13), (21, 15), (7, 21), (13, 20), (19, 21), (10, 26), (17, 26), (24, 20)):
        paint(icon, [(x - 1, y), (x, y - 1)], "f4fbff")
    icon.sparkle(27, 6)
    return icon
