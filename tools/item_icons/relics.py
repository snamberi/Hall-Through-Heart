"""Relics, runes, the nine pieces of the Ninefold Blade and the artifacts,
each drawn by hand (hand.py). Metal and stone are lit from the upper
left; whatever glows has a white-hot core, a coloured body and loose
light round it with no outline."""
import math

from icon_kit import Icon
from item_icons import item
from hand import (H, part, paint, poly, line, ell, lit, dome, cyl, bezier, blob, tube, lumps, leaf, halo, flame,
                  feather, LEAFG)

GOLD5 = ("fff4c0", "f6d870", "e0a838", "b07a24", "744818")
SILV5 = ("ffffff", "e4e8f2", "b8c0d0", "8a92a6", "5c6478")
IRON5 = ("c8d0dc", "8e96a4", "646c7c", "464c5a", "2e323e")
BLACK5 = ("7a7088", "54505e", "3a3644", "28242f", "18161e")
BONE5 = ("fffaf0", "efe6d0", "d0c4a4", "a8987a", "786a52")
COPPER5 = ("ffd0a8", "e8946a", "c06a44", "8e4a2e", "5e2e1c")
RUST5 = ("c8a080", "9a7458", "76563e", "56402e", "3a2a1e")
GLASS5 = ("ffffff", "e4f4fc", "bcdcec", "92bcd4", "6a98b4")


def _halo(icon, pts, colour):
    """Glow pixels, kept two pixels inside the frame so they stay clear of
    its edge at 16 px too."""
    halo(icon, [(min(29, max(2, x)), min(29, max(2, y))) for (x, y) in pts], colour)


def _hash(x, y, n):
    return (((x * 73856093) ^ (y * 19349663)) >> 3) % n


def _ring_tone(cols, cx, cy, rx, ry):
    """A metal ring or rim: lit on its upper left, dark on its lower right,
    a bright line on its inner lower-right lip."""
    def tone(x, y):
        v = lit(x + 0.5, y + 0.5, cx, cy, rx, ry)
        return cols[0] if v > 0.6 else cols[1] if v > 0.15 else cols[2] if v > -0.35 else cols[3]
    return tone


def _glow_line(icon, pts, core, body, tint):
    """A glowing crack or carving: 2-px wide, a white-hot line down its
    upper-left side, the colour beside it, and the material just below and
    right of it tinted by the light."""
    pix = set()
    for a, b in zip(pts, pts[1:]):
        pix |= set(line(a, b))
    wide = pix | {(x + 1, y) for (x, y) in pix} | {(x, y + 1) for (x, y) in pix}
    paint(icon, {(x + 1, y + 1) for (x, y) in wide} - wide, tint)
    paint(icon, wide, lambda x, y: core if (x, y) in pix and (x - 1, y) not in wide else body)
    return wide


# ================================================================ relics

@item("relic")
def relic():
    # An unknown relic: a small reliquary box of old gold with a glass
    # window showing a glowing splinter inside.
    icon = Icon()
    for x in (8, 24):
        blob(icon, GOLD5[2], x, 28, 2.0, GOLD5[:4])
    body = {(x, y) for y in range(13, 28) for x in range(7, 26)}
    part(icon, body, GOLD5[2], lambda x, y: GOLD5[0] if x == 7 or y == 13 else GOLD5[3] if x >= 24 else GOLD5[4] if y == 27 else GOLD5[1] if x < 12 else GOLD5[2])
    roof = poly([(5, 13), (16, 5), (27, 13)])
    part(icon, roof, GOLD5[2], lambda x, y: GOLD5[0] if x < 16 and (x - 1, y) not in roof else GOLD5[1] if x < 16 else GOLD5[3] if (x + 1, y) not in roof else GOLD5[2])
    paint(icon, [(x, 13) for x in range(5, 28)], GOLD5[3])
    blob(icon, GOLD5[2], 16, 4, 1.6, GOLD5[:4])
    win = {(x, y) for y in range(16, 25) for x in range(11, 22)}

    def w(x, y):
        if x in (11, 21) or y in (16, 24):
            return GOLD5[3] if x == 21 or y == 24 else GOLD5[4]
        d = abs(x - 16) + abs(y - 20) * 0.5
        return "fff8d8" if x == 16 and 18 <= y <= 22 else "c89040" if d < 2.5 else "4a3420" if d < 4.5 else "2a1e18"
    part(icon, win, "2a1e18", w)
    paint(icon, [(12, 17), (13, 17), (12, 18)], "f0e8d8")
    _halo(icon, [(16, 1), (3, 10), (29, 10), (2, 18), (30, 18)], "ffe0a0")
    return icon


@item("relic_hearthstone")
def relic_hearthstone():
    # A shard of a hearthstone: a warm orange-brown stone, a soot-black
    # face, a glowing ember line through it as if still in a fire.
    icon = Icon()
    stone = ("e8b080", "c08050", "9a6038", "744428", "4e2c18")
    shape = poly([(4, 22), (8, 9), (18, 4), (27, 10), (26, 23), (15, 28)])
    top = poly([(8, 9), (18, 4), (27, 10), (17, 13)])
    left = poly([(4, 22), (8, 9), (17, 13), (15, 28)])

    def t(x, y):
        if (x, y) in top:
            return "4a3a34" if (x + y) % 5 else "5e4a40"
        if (x, y) in left:
            return stone[1] if _hash(x, y, 7) else stone[0]
        return stone[3] if _hash(x, y, 6) else stone[2]
    part(icon, shape, stone[2], t)
    paint(icon, [(x, y) for (x, y) in shape if (x, y) in top and ((x, y + 1) not in top or (x - 1, y) not in top)], "6e5a50")
    _glow_line(icon, [(6, 20), (11, 18), (15, 20), (20, 16), (25, 17)], "fff4c0", "ff9a30", "c8602c")
    _halo(icon, [(3, 18), (28, 15), (12, 29), (22, 27)], "ffb040")
    return icon


@item("relic_tidewalker")
def relic_tidewalker():
    # The Tidewalker's scale: a great teal fish scale with a pearl set at
    # its base and wave lines across it.
    icon = Icon()
    teal = ("c8fff4", "6ad8cc", "3aa8a8", "26807e", "185858")
    scale = {(x, y) for (x, y) in ell(16, 14, 11, 12) if y <= 14} | poly([(5, 14), (27, 14), (16, 28)])
    tone = dome(teal[:4], 13, 10, 11, 14, hi=0.62, mid=0.1, lo=-0.45)

    def t(x, y):
        c = tone(x, y)
        wave = (y + 1.5 * math.sin(x * 0.6)) % 5
        if wave < 1 and 3 < y < 25:
            return teal[0] if x < 14 else teal[1]
        if wave < 2 and 3 < y < 25:
            return teal[3] if c != teal[0] else teal[1]
        return c
    part(icon, scale, teal[2], t)
    rim = {(x, y) for (x, y) in scale if any((x + dx, y + dy) not in scale for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    paint(icon, rim, lambda x, y: teal[1] if x < 16 and y < 16 else teal[4])
    paint(icon, [(9, 7), (10, 6), (11, 5)], "e8d8ff")
    blob(icon, "e4dcec", 16, 25, 3.0, ("ffffff", "fcf6ff", "e4dcec", "b4a8c4"))
    paint(icon, [(15, 23)], "ffffff")
    return icon


def _heart(cx, cy, r):
    return ell(cx - r * 0.55, cy - r * 0.2, r * 0.62, r * 0.6) | ell(cx + r * 0.55, cy - r * 0.2, r * 0.62, r * 0.6) | \
        poly([(cx - r * 1.15, cy), (cx + r * 1.15, cy), (cx, cy + r * 1.25)])


@item("relic_ember_heart")
def relic_ember_heart():
    # A heart of cooling magma, black crust cracked over orange fire,
    # little flames licking off its top.
    icon = Icon()
    for (x, h) in ((10, 6), (22, 6), (16, 4)):
        flame(icon, x, 10 if x != 16 else 11, h, 2.0)
    heart = _heart(16, 16, 11)
    crust = ("6a5450", "4a3a38", "342828", "221a1a")
    part(icon, heart, crust[2], dome(crust, 11, 11, 13, 13, hi=0.55, mid=0.05, lo=-0.5))
    _glow_line(icon, [(8, 11), (12, 15), (10, 20), (15, 23), (16, 26)], "fff0b0", "ff8a2a", "8a3a20")
    _glow_line(icon, [(23, 10), (20, 15), (22, 19), (16, 23)], "fff0b0", "ff8a2a", "8a3a20")
    _glow_line(icon, [(15, 13), (17, 17)], "ffd060", "e85a28", "6a2a1a")
    return icon


@item("relic_frostbound_eye")
def relic_frostbound_eye():
    # An eye sealed in a ball of ice, pale blue iris, frost round it.
    icon = Icon()
    ice = ("ffffff", "e4f6ff", "bce4f8", "8cc4e8", "5c98c4")
    orb = ell(16, 16, 12.5, 12.5)
    part(icon, orb, ice[2], dome(ice[:4], 13, 13, 12.5, 12.5, hi=0.7, mid=0.15, lo=-0.5))
    paint(icon, {p for p in orb if math.hypot(p[0] + 0.5 - 16, p[1] + 0.5 - 16) > 11.6}, lambda x, y: ice[2] if x + y < 30 else ice[4])
    white = {(x, y) for (x, y) in ell(16, 16, 8, 5.2)}
    paint(icon, white, lambda x, y: "fbfcff" if y < 16 else "d8e2f0")
    iris = ell(16, 16, 4, 4)
    paint(icon, iris, lambda x, y: "8ac0f0" if math.hypot(x + 0.5 - 16, y + 0.5 - 16) > 3 else "4a88c8" if y < 17 else "3a6aa8")
    paint(icon, ell(16, 16, 1.6, 1.6), "101828")
    paint(icon, [(14, 14), (15, 14)], "ffffff")
    paint(icon, [(8, 7), (9, 6), (10, 6), (7, 8)], "ffffff")
    for (x, y) in ((3, 16), (29, 16), (16, 2), (16, 30)):
        icon.sparkle(x, y, H("e8f8ff"))
    return icon


@item("relic_bloodvine")
def relic_bloodvine():
    # A locket wound round with a thorny red vine, a drop of blood at its
    # clasp.
    icon = Icon()
    chain = set(line((11, 2), (16, 5))) | set(line((21, 2), (16, 5)))
    part(icon, chain, GOLD5[2], lambda x, y: GOLD5[1] if (x + y) % 2 else GOLD5[3])
    frame = ell(16, 16, 10, 11)
    part(icon, frame, GOLD5[2], _ring_tone(GOLD5, 16, 16, 10, 11))
    face = ell(16, 16, 7.4, 8.4)
    red = ("e06070", "a8283c", "801a2c", "5a1020")
    part(icon, face, red[2], dome(red, 14, 13, 7.4, 8.4, hi=0.6, mid=0.1, lo=-0.5))
    heart = _heart(16, 15.5, 4)
    paint(icon, heart, lambda x, y: "ff8a9a" if x + y < 29 else "e03048" if x + y < 34 else "b01e34")
    vine = [(16 + math.cos(a) * 10.2, 16 + math.sin(a) * 11 + math.sin(a * 5) * 1.2) for a in (i * math.pi / 30 for i in range(61))]
    vpix = {(round(x), round(y)) for (x, y) in vine}
    paint(icon, vpix, lambda x, y: "6a1a24" if (x + y) % 3 else "9a2a34")
    for k in range(0, 60, 7):
        x, y = vine[k]
        nx, ny = math.cos(k * math.pi / 30), math.sin(k * math.pi / 30)
        _halo(icon, [(round(x + nx * 1.6), round(y + ny * 1.6))], "e8d8c0")
    drop = {(16, 27), (15, 28), (16, 28), (17, 28), (16, 29), (15, 29), (17, 29), (16, 30)}
    part(icon, drop, "c02030", lambda x, y: "ff8a94" if (x, y) == (15, 28) else "c02030" if y < 30 else "8a1424")
    return icon


@item("relic_gale_feather")
def relic_gale_feather():
    # A pale feather caught in its own little whirl of wind.
    icon = Icon()
    feather(icon, 3, 28, 4, ("ffffff", "eef4fa", "c6d4e4", "94a8c0"), shaft="ffffff", notch=3)
    whirl = []
    for i in range(36):
        a = math.radians(160 + i * 9)
        r = 5 + i * 0.28
        whirl.append((round(15 + math.cos(a) * r), round(17 + math.sin(a) * r * 0.62)))
    _halo(icon, [p for i, p in enumerate(whirl) if i % 4 != 3], "d0ecff")
    _halo(icon, [(4, 6), (27, 26), (6, 3)], "e8f8ff")
    return icon


@item("relic_ironroot")
def relic_ironroot():
    # A seed with an iron shell, a green shoot cracking out of its top and
    # root threads of iron below.
    icon = Icon()
    for pts in (((12, 24), (9, 27), (7, 31)), ((16, 25), (16, 28), (15, 31)), ((20, 24), (23, 27), (25, 31))):
        tube(icon, bezier(*pts, 10), 1.0, 0.6, IRON5[:4])
    seed = ell(16, 17, 8, 8.5)
    part(icon, seed, IRON5[2], dome(IRON5[:4], 13, 14, 8, 8.5, hi=0.6, mid=0.1, lo=-0.5))
    for y in (13, 18, 22):
        paint(icon, [(x, y) for x in range(9, 24) if (x, y) in seed and abs(x - 16) < 7 - abs(y - 17) * 0.4], IRON5[3])
    crack = [(16, 9), (15, 11), (17, 12), (16, 14)]
    paint(icon, [p for a, b in zip(crack, crack[1:]) for p in line(a, b)], IRON5[4])
    tube(icon, bezier((16, 10), (16, 7), (17, 5), 8), 1.1, 0.9, ("c0ec80", "7cc04a", "4a9030", "2c5c22"))
    leaf(icon, (17, 5), (24, 3), 2.0, bend=-1)
    leaf(icon, (16, 7), (10, 5), 1.6, bend=1, cols=("a0d868", "5ea838", "3a7a28", "22501c"))
    paint(icon, [(11, 12), (12, 11)], "f0f4fa")
    return icon


@item("relic_void_lens")
def relic_void_lens():
    # A round lens in a black rim through which the void shows: violet,
    # starred, a slow spiral.
    icon = Icon()
    rim = ell(16, 16, 13, 13)
    part(icon, rim, BLACK5[2], _ring_tone(BLACK5, 16, 16, 13, 13))
    lens = ell(16, 16, 10, 10)

    def v(x, y):
        dx, dy = x + 0.5 - 16, y + 0.5 - 16
        r = math.hypot(dx, dy)
        a = math.atan2(dy, dx)
        arm = math.sin(a * 2 - r * 0.7)
        if r < 1.5:
            return "f0e0ff"
        if arm > 0.75:
            return "b088f0" if r < 6 else "8058c8"
        if arm > 0.2:
            return "5a2e9a"
        return "2c1450" if r < 8 else "1e0c3a"
    part(icon, lens, "3a2068", v)
    for (x, y) in ((10, 11), (21, 10), (22, 20), (11, 21), (18, 24)):
        paint(icon, [(x, y)], "ffffff")
    paint(icon, [(9, 8), (8, 9), (8, 10), (10, 7)], "c8b8f0")
    return icon


@item("relic_gilded_idol")
def relic_gilded_idol():
    # A little gold idol of a seated, many-armed figure with ruby eyes.
    icon = Icon()
    plinth = {(x, y) for y in range(25, 30) for x in range(7, 26)}
    part(icon, plinth, GOLD5[3], lambda x, y: GOLD5[1] if y == 25 else GOLD5[3] if x < 24 else GOLD5[4])
    for s in (-1, 1):
        for (a, b, c) in (((16 + s * 4, 15), (16 + s * 9, 12), (16 + s * 12, 8)), ((16 + s * 4, 18), (16 + s * 9, 19), (16 + s * 12, 17))):
            tube(icon, bezier(a, b, c, 10), 1.3, 1.1, GOLD5[:4])
            blob(icon, GOLD5[2], c[0], c[1], 1.4, GOLD5[:4])
    body = poly([(10, 25), (11, 15), (14, 12), (18, 12), (21, 15), (22, 25)])
    part(icon, body, GOLD5[2], cyl(GOLD5[:4], 10, 22))
    legs = ell(16, 24, 7.5, 2.6)
    part(icon, legs, GOLD5[2], lambda x, y: GOLD5[1] if y < 24 else GOLD5[2] if x < 20 else GOLD5[3])
    head = ell(16, 8, 4.4, 4.6)
    part(icon, head, GOLD5[2], dome(GOLD5[:4], 14.5, 6.5, 4.4, 4.6, hi=0.55, mid=0.05, lo=-0.5))
    blob(icon, GOLD5[2], 16, 3, 1.4, GOLD5[:4])
    paint(icon, [(14, 8), (18, 8)], "e02838")
    paint(icon, [(14, 7)], "ff9aa4")
    icon.sparkle(26, 3, H("fff4c0"))
    return icon


@item("relic_stormheart")
def relic_stormheart():
    # A copper coil wound round a glass core where a bolt of lightning is
    # trapped.
    icon = Icon()
    core = {(x, y) for y in range(6, 27) for x in range(9, 24) if ((x + 0.5 - 16) / 7.5) ** 2 + ((y + 0.5 - 16.5) / 12) ** 2 <= 1}
    part(icon, core, GLASS5[2], lambda x, y: GLASS5[1] if x < 13 else GLASS5[2] if x < 20 else GLASS5[3])
    bolt = [(17, 8), (14, 14), (18, 16), (14, 25)]
    paint(icon, {p for a, b in zip(bolt, bolt[1:]) for p in line(a, b)}, "fffbe0")
    paint(icon, {(x + 1, y) for a, b in zip(bolt, bolt[1:]) for (x, y) in line(a, b)}, "f8e060")
    for y in range(9, 25, 4):
        coil = {(x, yy) for x in range(7, 26) for yy in (y, y + 1) if abs(x + 0.5 - 16) <= 9 and (yy == y or x < 10 or x > 22)}
        part(icon, coil, COPPER5[2], lambda x, yy, y=y: COPPER5[0] if yy == y and x < 14 else COPPER5[1] if yy == y else COPPER5[3] if x > 20 else COPPER5[2])
    for (y0, y1) in ((2, 6), (26, 30)):
        cap = {(x, y) for y in range(y0, y1 + 1) for x in range(10, 23)}
        part(icon, cap, IRON5[2], lambda x, y, y0=y0: IRON5[0] if y == y0 else IRON5[1] if x < 14 else IRON5[3] if x > 20 else IRON5[2])
    _halo(icon, [(4, 12), (28, 18), (5, 22), (27, 8), (3, 13)], "fff4a0")
    return icon


@item("relic_moonlit_bell")
def relic_moonlit_bell():
    # A small silver bell with a crescent moon on its face, pale light
    # ringing out from it.
    icon = Icon()
    loop = {(x, y) for (x, y) in ell(16, 4.5, 2.8, 2.6) if math.hypot(x + 0.5 - 16, y + 0.5 - 4.5) > 1.3}
    part(icon, loop, SILV5[2], _ring_tone(SILV5, 16, 4.5, 2.8, 2.6))
    bell = poly([(16, 6), (21, 8), (23, 13), (23, 21), (27, 25), (5, 25), (9, 21), (9, 13), (11, 8)])
    part(icon, bell, SILV5[2], cyl(SILV5[:4], 5, 27))
    lip = {(x, y) for y in (24, 25) for x in range(5, 28)}
    part(icon, lip, SILV5[2], lambda x, y: SILV5[1] if y == 24 and x < 18 else SILV5[3] if y == 25 else SILV5[2])
    blob(icon, IRON5[2], 16, 27.5, 1.8, IRON5[:4])
    moon = {p for p in ell(15, 16, 4, 4) if p not in ell(17, 15, 3.4, 3.4)}
    paint(icon, moon, lambda x, y: "fffbe8" if x < 14 else "e8e4ff")
    _halo(icon, [(2, 16), (30, 16), (3, 10), (29, 10), (2, 22), (30, 22), (4, 13), (28, 13)], "d8e0ff")
    return icon


@item("relic_grave_lantern")
def relic_grave_lantern():
    # A small rusted lantern with a green ghost-flame inside.
    icon = Icon()
    loop = {(x, y) for (x, y) in ell(16, 4.5, 3.6, 2.6) if math.hypot((x + 0.5 - 16) / 3.6, (y + 0.5 - 4.5) / 2.6) > 0.5}
    part(icon, loop, RUST5[2], _ring_tone(RUST5, 16, 4.5, 3.6, 2.6))
    cap = poly([(8, 9), (16, 5), (24, 9)]) | {(x, y) for y in (9, 10) for x in range(8, 25)}
    part(icon, cap, RUST5[2], lambda x, y: RUST5[0] if x < 16 and y < 10 else RUST5[3] if y == 10 or x > 20 else RUST5[1])
    glass = {(x, y) for y in range(11, 26) for x in range(9, 24)}

    def g(x, y):
        if x in (9, 16, 23):
            return RUST5[1] if x == 9 else RUST5[2] if x == 16 else RUST5[3]
        d = math.hypot(x - 16, (y - 20) * 0.8)
        return "4a7a58" if d < 4 else "2e4a3a" if d < 6.5 else "22362c"
    part(icon, glass, "22362c", g)
    ghost = ("f0fff4", "a0ffc0", "4ad888", "2a9a5a", "1a5a38")
    pts = bezier((16, 24), (15, 18), (17, 13), 16)
    fl = {}
    for y in range(13, 25):
        t = (24 - y) / 11
        cx = pts[min(int(t * 16), 16)][0]
        half = 3.2 * (1 - t) ** 0.7
        for x in range(10, 23):
            d = abs(x + 0.5 - cx - 0.5)
            if d <= half + 0.2 and x not in (16,):
                r = d / max(half, 0.6)
                fl[(x, y)] = ghost[0] if r < 0.35 and t < 0.6 else ghost[1] if r < 0.7 else ghost[2]
    paint(icon, fl, fl)
    base = {(x, y) for y in range(26, 30) for x in range(7, 26)}
    part(icon, base, RUST5[2], lambda x, y: RUST5[1] if y == 26 else RUST5[3] if x > 22 or y == 29 else RUST5[2])
    paint(icon, [(11, 27), (19, 28), (22, 27)], "8a5a2a")
    _halo(icon, [(5, 17), (27, 19), (6, 23), (26, 13)], "8affb0")
    return icon


# ================================================================== runes

STONE5 = ("b4b2c0", "8e8c9c", "6e6c7c", "52505e", "3a3846")


def _stone(icon, cols=STONE5):
    """A chunky rune stone: a flat face bevelled round, the bevel lit on
    the upper left and in shade on the lower right."""
    outer = poly([(8, 4), (24, 3), (28, 13), (25, 28), (8, 29), (4, 17)])
    inner = poly([(10, 6), (23, 6), (25, 13), (23, 26), (10, 26), (7, 17)])

    def t(x, y):
        if (x, y) in inner:
            return cols[2] if _hash(x, y, 13) else cols[3]
        v = lit(x + 0.5, y + 0.5, 16, 16, 12, 13)
        return cols[0] if v > 0.35 else cols[1] if v > -0.1 else cols[3] if v > -0.55 else cols[4]
    part(icon, outer, cols[2], t)
    return inner


def _carve(icon, strokes, core, body, tint, dark):
    """A carved sign glowing from inside: each stroke two pixels wide, the
    cut's upper-left wall in shadow, its floor alight."""
    cut = set()
    for pts in strokes:
        for a, b in zip(pts, pts[1:]):
            for (x, y) in line(a, b):
                cut |= {(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)}
    paint(icon, {(x - 1, y - 1) for (x, y) in cut} - cut, dark)
    paint(icon, {(x + 1, y + 1) for (x, y) in cut} - cut, tint)
    paint(icon, cut, lambda x, y: core if (x + 1, y) in cut and (x, y + 1) in cut and (x - 1, y) in cut else body)
    return cut


@item("rune_ember")
def rune_ember():
    # A rune stone carved with a flame sign, glowing orange.
    icon = Icon()
    _stone(icon)
    _carve(icon, [[(15, 7), (10, 15), (12, 22), (19, 22), (21, 15), (15, 7)], [(15, 13), (13, 18), (15, 20), (17, 18), (15, 13)]],
           "fff0b0", "ff8a3a", "a87068", "3a3846")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "ffb060")
    return icon


@item("rune_rime")
def rune_rime():
    # A rune stone with a six-pointed frost sign, glowing ice blue.
    icon = Icon()
    _stone(icon)
    strokes = []
    for a in range(0, 180, 60):
        dx, dy = math.cos(math.radians(a + 90)) * 8, math.sin(math.radians(a + 90)) * 8
        strokes.append([(round(15.5 - dx), round(15.5 - dy)), (round(15.5 + dx), round(15.5 + dy))])
    _carve(icon, strokes, "ffffff", "9ad8f0", "7e98b0", "3a3846")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "c0ecff")
    return icon


@item("rune_venom")
def rune_venom():
    # A rune stone carved with a fang dripping, glowing poison green.
    icon = Icon()
    _stone(icon)
    _carve(icon, [[(9, 8), (13, 19), (15, 9), (17, 19), (21, 8)]], "eaffc0", "8ad050", "6e8a68", "3a3846")
    for (x, y) in ((13, 22), (13, 23), (17, 22), (17, 24), (17, 25)):
        paint(icon, [(x, y)], "aaf070")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "b0f080")
    return icon


@item("rune_gloom")
def rune_gloom():
    # A dark rune stone with a closed eye sign, glowing faint violet.
    icon = Icon()
    dark = ("8a8498", "686276", "4e485c", "3a3446", "282230")
    _stone(icon, dark)
    _carve(icon, [[(7, 14), (11, 18), (15, 19), (19, 18), (23, 14)], [(9, 18), (8, 22)], [(13, 19), (13, 23)], [(18, 19), (19, 23)], [(22, 17), (23, 21)]],
           "e8d8ff", "a070e0", "5e4a7a", "1e1a26")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "b090ff")
    return icon


@item("rune_dawn")
def rune_dawn():
    # A pale rune stone with a rising sun sign, glowing gold.
    icon = Icon()
    pale = ("f4f0e4", "d8d0bc", "bcb2a0", "9a9080", "726a5c")
    _stone(icon, pale)
    _carve(icon, [[(7, 20), (23, 20)], [(10, 20), (11, 16), (15, 14), (19, 16), (20, 20)], [(15, 11), (15, 7)], [(9, 13), (7, 10)], [(21, 13), (23, 10)]],
           "fffbe0", "f0b030", "c8a878", "726a5c")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "ffd860")
    return icon


@item("rune_gale")
def rune_gale():
    # A rune stone carved with three swirling wind lines, glowing pale
    # green.
    icon = Icon()
    _stone(icon)
    strokes = [[(7, y), (12, y - 2), (18, y), (21, y - 2), (20, y - 4)] for y in (11, 17, 23)]
    _carve(icon, strokes, "f0fff4", "a8f0c0", "7e9a8a", "3a3846")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "c0f8d0")
    return icon


@item("rune_stone")
def rune_stone():
    # A heavy rune stone with a square mountain sign, glowing earthy amber.
    icon = Icon()
    earth = ("c4b8a8", "a09484", "7e7466", "605850", "443e38")
    _stone(icon, earth)
    _carve(icon, [[(8, 22), (12, 11), (15, 16), (18, 9), (23, 22), (8, 22)]], "fff0c0", "d8a050", "9a8060", "443e38")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "e8b860")
    return icon


@item("rune_blood")
def rune_blood():
    # A dark red rune stone with a heart-and-drop sign, glowing crimson.
    icon = Icon()
    red = ("a87078", "84525a", "684048", "4e3036", "362026")
    _stone(icon, red)
    _carve(icon, [[(15, 21), (9, 14), (10, 9), (15, 11), (20, 9), (21, 14), (15, 21)], [(15, 24), (15, 25)]],
           "ffd0d8", "ff5a6a", "a05058", "2a161c")
    _halo(icon, [(1, 12), (30, 20), (16, 0)], "ff8a9a")
    return icon


# ============================================================ blade pieces

@item("pommel_hollow")
def pommel_hollow():
    # A pommel carved from bone, hollow, a small skull worked into its end.
    icon = Icon()
    tang = {(x, y) for y in range(2, 11) for x in range(14, 19)}
    part(icon, tang, IRON5[2], lambda x, y: IRON5[1] if x == 14 else IRON5[3] if x == 18 else IRON5[2])
    collar = {(x, y) for y in range(9, 12) for x in range(11, 22)}
    part(icon, collar, GOLD5[2], lambda x, y: GOLD5[1] if y == 9 else GOLD5[3] if y == 11 else GOLD5[2])
    skull = ell(16, 20, 8.5, 9)
    part(icon, skull, BONE5[2], dome(BONE5[:4], 13.5, 16.5, 8.5, 9, hi=0.55, mid=0.05, lo=-0.5))
    for x0 in (11, 18):
        eye = ell(x0 + 1.5, 19, 2, 1.8)
        paint(icon, eye, lambda x, y: "1e1614" if y > 18 or x > x0 else "4a3a30")
    paint(icon, [(16, 22), (15, 23), (17, 23)], "4a3a30")
    paint(icon, [(x, 26) for x in range(12, 21)], BONE5[3])
    paint(icon, [(x, 26) for x in (13, 15, 17, 19)], BONE5[1])
    paint(icon, [(x, 25) for x in range(12, 21) if x % 2 == 0], "6a5a48")
    return icon


@item("guard_cinder")
def guard_cinder():
    # A crossguard forged in fire: black iron with glowing seams, its ends
    # flaring like flames.
    icon = Icon()
    flame(icon, 3, 13, 5, 1.8)
    flame(icon, 29, 13, 5, 1.8)
    bar = poly([(2, 14), (7, 11), (25, 11), (30, 14), (28, 19), (24, 17), (8, 17), (4, 19)])
    part(icon, bar, BLACK5[2], lambda x, y: BLACK5[0] if y == 11 or (x, y - 1) not in bar and x < 16 else BLACK5[1] if y < 14 else BLACK5[3] if y > 16 else BLACK5[2])
    grip = {(x, y) for y in range(17, 30) for x in range(13, 20)}
    part(icon, grip, BLACK5[2], lambda x, y: BLACK5[1] if x == 13 else BLACK5[4] if x == 19 else BLACK5[3] if (y - 17) % 3 == 2 else BLACK5[2])
    _glow_line(icon, [(4, 14), (27, 14)], "fff0b0", "ff8a2a", "6a3020")
    blob(icon, "ff7a2a", 16, 14, 2.4, ("fffbe0", "ffd060", "ff7a2a", "b03a18"))
    paint(icon, [(14, 20), (15, 23), (16, 26)], "ff8a2a")
    return icon


@item("edge_frost")
def edge_frost():
    # A length of blade edge, ice-clear blue, frost growing along it.
    icon = Icon()
    ice = ("ffffff", "e0f4ff", "a8dcf4", "78b8e0", "4a8ab8")
    blade = poly([(4, 25), (24, 5), (28, 3), (27, 7), (7, 28)])

    def t(x, y):
        d = (x + y) - 31
        if d <= -3:
            return ice[1]
        if d <= -1:
            return ice[2]
        if d <= 1:
            return ice[3]
        return ice[4]
    part(icon, blade, ice[3], t)
    paint(icon, [(x, 30 - x) for x in range(6, 26)], "ffffff")
    for (x, y) in ((10, 22), (15, 17), (20, 12), (24, 9)):
        _halo(icon, [(x - 3, y - 3), (x - 4, y - 2), (x - 2, y - 4), (x - 4, y - 4)], "f0faff")
    icon.sparkle(28, 1, H("e8f8ff"))
    return icon


@item("grip_pale")
def grip_pale():
    # A sword grip wrapped in pale white leather, cold to the touch, a thin
    # silver wire spiralling round it.
    icon = Icon()
    pale = ("ffffff", "f2eef6", "d8d2e2", "b0a8c0", "8a82a0")
    grip = {(x, y) for y in range(4, 29) for x in range(10, 22)}

    def t(x, y):
        c = cyl(pale[:4], 10, 21)(x, y)
        k = (y - 4 + (x - 10) * 0.4) % 4
        if k < 1:
            return SILV5[1] if x < 15 else SILV5[2] if x < 19 else SILV5[3]
        if k < 1.7:
            return pale[3] if c != pale[0] else pale[2]
        return c
    part(icon, grip, pale[2], t)
    for (y0, y1) in ((2, 4), (28, 30)):
        cap = {(x, y) for y in range(y0, y1 + 1) for x in range(8, 24)}
        part(icon, cap, SILV5[2], lambda x, y, y0=y0: SILV5[0] if y == y0 and x < 18 else SILV5[1] if x < 13 else SILV5[3] if x > 20 else SILV5[2])
    return icon


@item("wrap_briar")
def wrap_briar():
    # A coil of grip-wrapping made of briar: green-brown vine with thorns
    # and a single red bloom.
    icon = Icon()
    vine = ("a8b878", "7a8a4a", "5a6a34", "3c4a22")
    pts = [(16 + math.cos(a) * 11, 17 + math.sin(a) * 10) for a in (i * math.pi / 24 for i in range(49))]
    tube(icon, pts, 2.4, 2.4, vine)
    for k in range(0, 48, 5):
        a = k * math.pi / 24
        x, y = 16 + math.cos(a) * 13.4, 17 + math.sin(a) * 12.4
        part(icon, {(round(x), round(y))}, "d8c8a8", lambda px, py: "f0e4c8")
    leaf(icon, (8, 9), (3, 4), 1.8, bend=1)
    for k in range(5):
        a = math.radians(-90 + k * 72)
        leaf(icon, (24, 7), (24 + math.cos(a) * 5, 7 + math.sin(a) * 5), 2.0, cols=("ff9aa4", "e03446", "b01e34", "7c1028"), vein=False)
    blob(icon, "f0c040", 24, 7, 1.2, ("fff4c0", "f8d860", "e0a830", "a86a18"))
    return icon


@item("fuller_dune")
def fuller_dune():
    # A sun-baked fuller: a strip of blade steel gone gold with heat, sand
    # ripples etched along it.
    icon = Icon()
    sun = ("fff4c8", "f0cc78", "d8a850", "b07e30", "7a5420")
    blade = poly([(3, 25), (24, 4), (28, 4), (27, 8), (6, 28)])

    def t(x, y):
        d = (x + y) - 32
        if d <= -3:
            return sun[1]
        if abs(d) <= 1:
            return sun[3] if d >= 0 else sun[2]
        if d < 0:
            return sun[2]
        return sun[3]
    part(icon, blade, sun[2], t)
    for k in range(5, 26, 4):
        paint(icon, [(k, 30 - k), (k + 1, 30 - k), (k + 1, 29 - k)], sun[4])
        paint(icon, [(k - 1, 30 - k)], sun[0])
    paint(icon, [(x, 28 - x) for x in range(4, 25)], sun[0])
    icon.sparkle(27, 2, H("fff4c8"))
    return icon


@item("core_molten")
def core_molten():
    # A molten core in an iron cage: a white-hot ball, the bars glowing red.
    icon = Icon()
    hot = ("fffbe0", "ffe070", "ffa030", "e85a28", "a82a18")
    ball = ell(16, 16, 9.5, 9.5)
    part(icon, ball, hot[2], lambda x, y: hot[0] if math.hypot(x + 0.5 - 14.5, y + 0.5 - 14.5) < 3 else hot[1] if math.hypot(x + 0.5 - 15, y + 0.5 - 15) < 6 else hot[2] if lit(x, y, 16, 16, 9.5, 9.5) > -0.4 else hot[3])
    bars = set()
    for x in (9, 23):
        for y in range(5, 28):
            bx = round(16 + (x - 16) * math.cos((y - 16) / 12.5 * math.pi / 2) * 1.15)
            bars.add((bx, y))
    bars |= {(16, y) for y in range(5, 28)} | {(x, 16) for x in range(5, 28)}
    part(icon, bars, "8a3020", lambda x, y: "d86a38" if (x < 16 and y != 16) or (y == 16 and x < 16) else "8a3020")
    _halo(icon, [(16, 2), (3, 16), (29, 16), (16, 30), (6, 6), (26, 26)], "ffb040")
    return icon


@item("gem_eye")
def gem_eye():
    # The Unblinking Gem: a gold-set gem shaped like an eye, its pupil a
    # slit, always open.
    icon = Icon()
    setting = poly([(2, 16), (8, 8), (16, 6), (24, 8), (30, 16), (24, 24), (16, 26), (8, 24)])
    part(icon, setting, GOLD5[2], lambda x, y: GOLD5[0] if y < 12 and x < 16 else GOLD5[1] if y < 16 else GOLD5[3] if x > 16 else GOLD5[2])
    gem = poly([(5, 16), (11, 10), (16, 9), (21, 10), (27, 16), (21, 22), (16, 23), (11, 22)])
    green = ("d8ffc0", "80e878", "48c060", "2a8a48", "1a5a30")

    def g(x, y):
        r = math.hypot(x + 0.5 - 16, (y + 0.5 - 16) * 1.4)
        if r < 6:
            return "f0f070" if x + y < 31 else "c0d040"
        if x + y < 24:
            return green[1]
        return green[2] if y < 16 else green[3]
    part(icon, gem, green[2], g)
    paint(icon, {(x, y) for y in range(11, 22) for x in (15, 16) if abs(y - 16) < 5.5 - abs(x - 15.5)}, "101810")
    paint(icon, [(13, 12), (12, 13)], "ffffff")
    paint(icon, [(x, y) for (x, y) in gem if (x, y + 1) not in gem], green[4])
    return icon


@item("heart_blade")
def heart_blade():
    # The Heart of the Blade: the blade's centre, a broad pale steel piece
    # with a beating red heart set in it.
    icon = Icon()
    steel = ("ffffff", "eceaf8", "c8c6dc", "9a98b4", "6e6c88")
    blade = poly([(16, 2), (23, 10), (21, 30), (11, 30), (9, 10)])
    part(icon, blade, steel[2], lambda x, y: steel[0] if x == 15 else steel[1] if x < 15 else steel[2] if x < 19 else steel[3])
    paint(icon, [(16, y) for y in range(4, 29)], steel[3])
    heart = _heart(16, 15, 5)
    part(icon, heart, "d02840", lambda x, y: "ff8a9a" if x + y < 27 else "e03048" if x + y < 33 else "a01830")
    paint(icon, [(13, 13)], "ffe0e4")
    _halo(icon, [(6, 14), (26, 14), (5, 17), (27, 17)], "ff8a9a")
    return icon


# ============================================================== artifacts

@item("gravecaller")
def gravecaller():
    # Gravecaller: a crooked black wand topped with a small skull whose eyes
    # burn spirit green, wisps curling off it.
    icon = Icon()
    tube(icon, bezier((4, 30), (11, 21), (18, 15), 20), 1.6, 1.2, BLACK5[:4])
    skull = ell(22, 9, 6, 5.6) | {(x, y) for y in range(12, 17) for x in range(19, 26)}
    part(icon, skull, BONE5[2], dome(BONE5[:4], 20, 7, 6, 7, hi=0.55, mid=0.05, lo=-0.5))
    for x in (19, 24):
        paint(icon, [(x, 10), (x + 1, 10), (x, 11), (x + 1, 11)], "1e1614")
        paint(icon, [(x, 10)], "aaffc8")
    paint(icon, [(22, 13)], "4a3a30")
    paint(icon, [(x, 16) for x in range(20, 25) if x % 2], BONE5[3])
    _halo(icon, [(14, 5), (12, 3), (13, 1), (30, 6), (29, 3), (29, 1), (17, 1)], "8affb0")
    return icon


@item("matron_lantern")
def matron_lantern():
    # The Matron's lantern: a tall brass lantern with a warm, too-bright
    # light and a ribbon tied to its handle.
    icon = Icon()
    loop = {(x, y) for (x, y) in ell(16, 5, 4, 3) if math.hypot((x + 0.5 - 16) / 4, (y + 0.5 - 5) / 3) > 0.55}
    part(icon, loop, GOLD5[2], _ring_tone(GOLD5, 16, 5, 4, 3))
    rib = poly([(20, 4), (26, 2), (26, 7)]) | poly([(20, 4), (25, 9), (22, 9)])
    part(icon, rib, "e07a98", lambda x, y: "ffc0d0" if x + y < 26 else "e07a98" if y < 6 else "b04a6a")
    cap = poly([(8, 10), (16, 6), (24, 10)]) | {(x, y) for y in (10, 11) for x in range(7, 26)}
    part(icon, cap, GOLD5[2], lambda x, y: GOLD5[0] if x < 16 and y < 10 else GOLD5[3] if y == 11 or x > 21 else GOLD5[1])
    glass = {(x, y) for y in range(12, 26) for x in range(9, 24)}

    def g(x, y):
        if x in (9, 16, 23):
            return GOLD5[1] if x == 9 else GOLD5[2] if x == 16 else GOLD5[3]
        d = math.hypot(x - 16, (y - 19) * 0.8)
        return "ffffff" if d < 3 else "fff8d0" if d < 5.5 else "ffe48a"
    part(icon, glass, "ffe48a", g)
    base = {(x, y) for y in range(26, 30) for x in range(6, 27)}
    part(icon, base, GOLD5[2], lambda x, y: GOLD5[1] if y == 26 else GOLD5[3] if y == 29 or x > 24 else GOLD5[2])
    _halo(icon, [(3, 16), (29, 16), (4, 22), (28, 22), (2, 19), (30, 19), (5, 12), (27, 12)], "fff0c0")
    return icon


@item("benefactor_pen")
def benefactor_pen():
    # The Benefactor's pen: a black quill pen with a silver nib, a drop of
    # dark ink hanging from it.
    icon = Icon()
    feather(icon, 3, 25, 5, ("b0a8c4", "6e6884", "44405a", "2a2638"), shaft="c8c0d8", quill=3, notch=3)
    nib = poly([(4, 27), (8, 23), (10, 25), (5, 29)])
    part(icon, nib, SILV5[2], lambda x, y: SILV5[0] if x + y < 31 else SILV5[2] if x + y < 33 else SILV5[3])
    paint(icon, [(6, 27), (7, 26)], SILV5[4])
    drop = {(3, 29), (3, 30), (2, 30), (4, 30), (3, 31)}
    part(icon, drop, "1a1424", lambda x, y: "5a4a78" if (x, y) == (2, 30) else "1a1424")
    return icon
