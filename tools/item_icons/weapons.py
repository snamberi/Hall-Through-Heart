"""Weapons, each drawn by its own routine. They lie on the diagonal from the
grip at the lower left to the point at the upper right; k runs along the
weapon (x - y) and d across it (x + y - 31, negative toward the upper left).
"""
import math
import random

from icon_kit import Icon, ramp, hex_rgb, mix, blade, grip, guard, pommel, across, at, near
from item_icons import item
from palette import (STEEL, IRON, DARK_IRON, GOLD, SILVER, MITHRIL, WOOD, DARK_WOOD, PALE_WOOD, LEATHER, DARK_LEATHER,
                     HEART, HEART_DARK, FROST, EMBER, BONE, CLOTH_RED, NAVY, WHITE)


def _px(icon, k, d, colour, outline=True):
    p = at(k, d) or at(k, d + 1)
    if p:
        icon.put(p[0], p[1], colour if isinstance(colour, tuple) else hex_rgb(colour), part=False)
        if not outline:
            icon.no_outline.add(p)


def _recolour(icon, k, d, colour):
    p = at(k, d)
    if p and p in icon.colour:
        icon.colour[p] = colour if isinstance(colour, tuple) else hex_rgb(colour)


def _shaft(icon, k0, k1, wood, half=1):
    tones = ramp(wood)
    p = icon.km(lambda k, d: k0 <= k <= k1 and abs(d) <= half, tones)
    across(icon, p, tones)
    return p


# ----------------------------------------------------------------- swords

@item("sword")
def sword():
    # The plain arming sword: bright steel, a fuller, a brass cross with
    # small curled ends, a brown wrapped grip and a round brass pommel.
    icon = Icon()
    st = ramp(STEEL)
    blade(icon, st, -9, 25, 2.2, tip=6, fuller=(-7, 16, st[3]))
    guard(icon, ramp(GOLD), -11, 6, 1, curl=2)
    grip(icon, ramp(DARK_LEATHER), -21, -13, 1, wrap=ramp(DARK_LEATHER)[3])
    pommel(icon, ramp(GOLD), -23, 1.9)
    icon.sparkle(*near(20, -1))
    return icon


@item("dark_sword")
def dark_sword():
    # Void-forged: a black-violet blade with a saw-toothed back edge, a
    # glowing violet seam, a guard of two swept bat wings, a violet eye.
    icon = Icon()
    st = ramp("5a4e72")
    px = blade(icon, st, -9, 25, 2.4, tip=7)
    for k in range(-6, 20, 3):
        icon.km(lambda kk, d, k=k: k <= kk <= k + 1 and -4 <= d <= -2, st)
    for k in range(-7, 19):
        _recolour(icon, k, 0 if k % 2 == 0 else -1, "b080ff")
    guard(icon, ramp("3a2a50"), -11, 7, 1, curl=-3)
    for d in (-6, -7, 6, 7):
        _px(icon, -13 + abs(d) // 3, d, ramp("3a2a50")[2])
    grip(icon, ramp("2a2038"), -21, -13, 1, wrap=ramp("7a52c0")[3])
    pommel(icon, ramp("3a2a50"), -23, 1.9)
    _recolour(icon, -11, 0, "e0c0ff")
    _recolour(icon, -11, -1, "c08cff")
    return icon


@item("flame_sword")
def flame_sword():
    # A wavy flamberge blade heated orange to the edge, flames licking up
    # its back, a red-wrapped grip and a gold sun guard.
    icon = Icon()
    hot = ramp("f0c8a0")

    def wavy(k, d):
        if not -9 <= k <= 25:
            return False
        w = 2.3 + 0.8 * math.sin(k * 0.9)
        if k > 19:
            w *= (25 - k) / 6
        return abs(d - 0.6 * math.sin(k * 0.9)) <= w
    p = icon.km(wavy, hot)
    across(icon, p, hot)
    for (x, y) in p:
        if (x + 1, y) not in p or (x, y + 1) not in p:
            icon.colour[(x, y)] = hex_rgb("ff7a2a")
    for k in range(-7, 20):
        _recolour(icon, k, 0 if k % 2 == 0 else 1, "ffe8a0")
    r = random.Random(3)
    fl = [hex_rgb(c) for c in ("ffe070", "ffa040", "e05a2a", "a83228")]
    for k in range(-5, 21, 3):
        for h in range(r.randint(2, 4)):
            _px(icon, k + (h % 2), -4 - h, fl[min(h, 3)], outline=False)
    guard(icon, ramp(GOLD), -11, 5, 1, curl=3)
    grip(icon, ramp(CLOTH_RED), -21, -13, 1, wrap=ramp(CLOTH_RED)[3])
    pommel(icon, ramp(GOLD), -23, 2.0)
    _recolour(icon, -23, 0, "ff6a2a")
    return icon


@item("frost_sword")
def frost_sword():
    # Ice-blue steel with crystals grown along its edge, a silver guard
    # bent up like icicles, a navy grip and a frost-gem pommel.
    icon = Icon()
    st = ramp(FROST)
    blade(icon, st, -9, 25, 2.2, tip=6, fuller=(-7, 16, st[3]))
    ice = ramp("dff4ff")
    for k in (-4, 2, 8, 14):
        icon.km(lambda kk, d, k=k: abs(kk - k) <= 1.5 - (-d - 3) * 0.5 and -6 <= d <= -2, ice)
    guard(icon, ramp(SILVER), -11, 6, 1, curl=-2)
    for d in (-6, 6):
        _px(icon, -10, d, "dff4ff")
    grip(icon, ramp(NAVY), -21, -13, 1, wrap=ramp(NAVY)[0])
    icon.km(lambda k, d: (k + 23) ** 2 * 0.5 + d * d * 0.5 <= 4, ramp("8ad8ff"))
    _recolour(icon, -24, -1, WHITE)
    icon.sparkle(*near(10, -5))
    return icon


@item("ninefold_blade")
def ninefold_blade():
    # The mythic sword: a broad pale blade with nine gold marks down its
    # fuller (one for each sworn keeper), a winged gold guard set with a
    # heart-red stone, a heart-red grip.
    icon = Icon()
    st = ramp("f0ecff")
    blade(icon, st, -10, 27, 2.8, tip=7, fuller=(-8, 18, st[3]))
    for n in range(9):
        _recolour(icon, -7 + n * 3, 0 if (-7 + n * 3) % 2 == 0 else -1, GOLD)
    g = ramp(GOLD)
    guard(icon, g, -12, 8, 1, curl=3)
    for d in (-8, -9, 8, 9):
        _px(icon, -9 + (abs(d) - 8), d, g[1])
    icon.km(lambda k, d: (k + 12) ** 2 + d * d <= 3, ramp(HEART))
    _recolour(icon, -13, -1, "ffb0b8")
    grip(icon, ramp(HEART_DARK), -23, -14, 1, wrap=ramp(GOLD)[3])
    pommel(icon, g, -25, 2.0)
    icon.sparkle(*near(22, -1))
    return icon


@item("stormcaller")
def stormcaller():
    # A blue-grey blade with a forked lightning bolt down its middle, a
    # guard swept back like wings, a navy grip, a pale yellow spark stone.
    icon = Icon()
    st = ramp("c8d8f0")
    blade(icon, st, -9, 25, 2.3, tip=6)
    d = 0
    for k in range(-7, 21):
        if k % 3 == 0:
            d = 1 if d <= 0 else -1
        _recolour(icon, k, d, "fff4a0")
        _recolour(icon, k, d + (1 if d < 0 else -1), "fffad8")
    wing = ramp("4a6ab0")
    icon.km(lambda k, dd: -13 <= k <= -10 and abs(dd) <= 7 and k <= -10 - (abs(dd) - 2) * 0.5, wing)
    grip(icon, ramp(NAVY), -21, -14, 1, wrap=ramp(NAVY)[0])
    icon.km(lambda k, dd: (k + 23) ** 2 * 0.5 + dd * dd * 0.5 <= 4, ramp("f0e070"))
    for k, dd in ((24, -3), (25, -4), (18, 4), (19, 5)):
        _px(icon, k, dd, "fff4a0", outline=False)
    return icon


@item("greatsword")
def greatsword():
    # A long two-hander: wide blade, a plain square ricasso above a long
    # straight cross, a long leather grip and a heavy iron pommel.
    icon = Icon()
    st = ramp(STEEL)
    blade(icon, st, -11, 28, 3.0, tip=7, fuller=(-6, 18, st[3]))
    icon.km(lambda k, d: -11 <= k <= -8 and abs(d) <= 1.6, ramp(IRON))
    guard(icon, ramp(IRON), -13, 8, 1, curl=0)
    grip(icon, ramp(LEATHER), -25, -15, 1, wrap=ramp(DARK_LEATHER)[2])
    icon.km(lambda k, d: abs(k + 27) <= 1.5 and abs(d) <= 2.2, ramp(DARK_IRON))
    return icon


@item("executioner")
def executioner():
    # A broad flat-ended headsman's blade with no point, nicked along the
    # edge, a hole through the end, a plain iron bar and a black grip.
    icon = Icon()
    st = ramp("9aa2ae")
    p = icon.km(lambda k, d: -11 <= k <= 25 and -3.8 <= d <= 3.2, st)
    across(icon, p, st)
    for k in (2, 9, 16):
        _recolour(icon, k, 4 - (k % 2), "4a4e5a")
    icon.km(lambda k, d: (k - 20) ** 2 + d * d <= 1.2, [hex_rgb("1a1420")] * 5)
    for (x, y) in list(p):
        if x - y >= 24:
            icon.colour[(x, y)] = st[1]
    guard(icon, ramp(DARK_IRON), -12, 6, 1, curl=0)
    grip(icon, ramp("3a2a2a"), -25, -14, 1, wrap=ramp("3a2a2a")[0])
    pommel(icon, ramp(DARK_IRON), -27, 1.8)
    return icon


@item("pulsebrand")
def pulsebrand():
    # A two-hander from the Heartbound: a pinkish blade with red veins
    # branching from its middle, a guard shaped like the two lobes of a
    # heart, a heart-red stone that glows.
    icon = Icon()
    st = ramp("eccacc")
    blade(icon, st, -11, 27, 3.0, tip=7)
    vein = hex_rgb(HEART)
    for k in range(-8, 20):
        _recolour(icon, k, 0 if k % 2 == 0 else 1, vein)
    for k in (-3, 4, 11):
        for s in (1, 2):
            _recolour(icon, k + s, -s if (k + s) % 2 else -s - 1, ramp(HEART)[1])
            _recolour(icon, k + s, s + 1 if (k + s) % 2 else s, ramp(HEART)[1])
    hd = ramp(HEART_DARK)
    icon.km(lambda k, d: (k + 13 - abs(d) * 0.25) ** 2 * 1.4 + (abs(d) - 4) ** 2 <= 7, hd)
    icon.km(lambda k, d: (k + 13) ** 2 + d * d <= 3, ramp(HEART))
    _recolour(icon, -14, -1, "ffc0c8")
    grip(icon, ramp(DARK_LEATHER), -24, -16, 1, wrap=hd[2])
    pommel(icon, hd, -26, 1.9)
    return icon


@item("katana")
def katana():
    # A long curved single edge with a white temper line, a round dark
    # guard, a white-wrapped grip with dark diamonds, and no pommel knob.
    icon = Icon()
    st = ramp("dce4ec")
    px = blade(icon, st, -8, 27, 1.6, tip=5, curve=0.6)
    for (x, y) in px:
        k = x - y
        bend = -0.6 * ((k + 8) / 35) ** 2 * 6
        if x + y - 31 - bend >= 0.5 and (x + 1, y) in px and (x, y + 1) in px:
            icon.colour[(x, y)] = hex_rgb("f4f8ff")
    icon.km(lambda k, d: (k + 10) ** 2 * 2.5 + d * d <= 12, ramp("3a3a4a"))
    _recolour(icon, -10, -3, GOLD)
    g = grip(icon, ramp("e8e0d0"), -25, -12, 1)
    for (x, y) in g:
        if (x - y) % 3 == 0 and x + y - 31 == 0:
            icon.colour[(x, y)] = hex_rgb("2a2a3a")
        elif (x - y) % 3 == 1 and abs(x + y - 31) == 1:
            icon.colour[(x, y)] = hex_rgb("2a2a3a")
    _shaft(icon, -27, -26, "3a3a4a", 1)
    return icon


@item("dagger")
def dagger():
    # A short double-edged dagger: a leaf blade, a straight short cross, a
    # ribbed grip, a pommel like a ring.
    icon = Icon()
    st = ramp(STEEL)
    blade(icon, st, -4, 19, 2.4, tip=7, fuller=(-2, 10, st[3]))
    guard(icon, ramp(IRON), -6, 5, 1, curl=1)
    grip(icon, ramp(LEATHER), -14, -8, 1, wrap=ramp(DARK_LEATHER)[2])
    icon.km(lambda k, d: 1.3 <= math.hypot((k + 17) * 0.8, d * 0.8) <= 2.6, ramp(IRON))
    return icon


@item("fang")
def fang():
    # A knife made from a great beast's fang: a curved ivory tooth for the
    # blade, the root wrapped in hide and lashed with cord.
    icon = Icon()
    b = ramp("f0e8d0")

    def tooth(k, d):
        if not -4 <= k <= 21:
            return False
        t = (k + 4) / 25
        bend = 5.0 * t * t
        w = 3.2 * (1 - t) ** 0.7 + 0.3
        return abs(d + bend - 0.5) <= w
    p = icon.km(tooth, b)
    across(icon, p, b, lambda k: -5.0 * ((k + 4) / 25) ** 2 + 0.5)
    for k in (0, 5, 10):
        _recolour(icon, k, 2 + (k % 2), "c8b898")
    icon.km(lambda k, d: -7 <= k <= -3 and abs(d) <= 3, ramp("c8b898"))
    grip(icon, ramp(LEATHER), -17, -6, 1, wrap=ramp(DARK_LEATHER)[3])
    for k in (-6, -9):
        icon.km(lambda kk, d, k=k: kk == k and abs(d) <= 2, ramp("d8c8a0"))
    return icon


@item("frostbite")
def frostbite():
    # A dagger of clear ice: pale glass-blue with a darker core, three
    # sharp crystals for a guard, a navy grip with a silver cap.
    icon = Icon()
    st = ramp("bfe8f8")
    p = blade(icon, st, -4, 20, 2.2, tip=8)
    for (x, y) in p:
        if x + y - 31 in (0, 1) and (x - y) < 14:
            icon.colour[(x, y)] = hex_rgb("7ab8d8")
    ice = ramp("dff4ff")
    for d0 in (-4, 4):
        icon.km(lambda k, d, d0=d0: abs(d - d0) <= 2.2 - abs(k + 6) * 0.8 and -9 <= k <= -4, ice)
    icon.km(lambda k, d: -7 <= k <= -5 and abs(d) <= 2, ice)
    grip(icon, ramp(NAVY), -15, -8, 1, wrap=ramp(NAVY)[0])
    pommel(icon, ramp(SILVER), -17, 1.6)
    icon.sparkle(*near(12, -1))
    return icon


# ----------------------------------------------------------------- axes

def _bit(k, d, kc, reach, span, neck, beard, side):
    s = -d * side
    if s < 1:
        return False
    t = min(s / reach, 1.0)
    centre = kc - beard * t
    half = neck + (span - neck) * t ** 1.6
    bulge = 1.6 * max(0.0, 1 - ((k - centre) / max(half, 1)) ** 2)
    return s <= reach + bulge and abs(k - centre) <= half


def _light_bit(icon, pixels, tones, side, reach, edge=None):
    for (x, y) in pixels:
        s = -(x + y - 31) * side
        outer = (x - side, y - side) not in pixels or ((x - side, y) not in pixels and (x, y - side) not in pixels)
        if outer:
            icon.colour[(x, y)] = hex_rgb(edge) if edge else tones[0]
        elif (x - 2 * side, y - 2 * side) not in pixels:
            icon.colour[(x, y)] = tones[1]
        elif s < reach * 0.3:
            icon.colour[(x, y)] = tones[3]
        elif (x + 1, y) not in pixels or (x, y + 1) not in pixels:
            icon.colour[(x, y)] = tones[4]
        else:
            icon.colour[(x, y)] = tones[2]


@item("axe")
def axe():
    # A woodsman's bearded axe: a long ash haft, an iron head with a bright
    # ground edge, an iron collar where it is wedged, a leather grip.
    icon = Icon()
    _shaft(icon, -25, 21, WOOD)
    st = ramp(STEEL)
    p = icon.km(lambda k, d: _bit(k, d, 15, 15, 10, 3, 3, -1), st)
    _light_bit(icon, p, st, -1, 15)
    icon.km(lambda k, d: 11 <= k <= 19 and abs(d) <= 1, ramp(DARK_IRON))
    icon.km(lambda k, d: 12 <= k <= 18 and 1 <= d <= 3, ramp(DARK_IRON))
    _recolour(icon, 15, 0, "c8ccd8")
    grip(icon, ramp(LEATHER), -25, -16, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


@item("bloodthirst")
def bloodthirst():
    # A double-bitted war axe in blood-red steel, its edges pale pink where
    # they are honed, blood running in a groove, a gold band.
    icon = Icon()
    _shaft(icon, -25, 22, DARK_WOOD)
    st = ramp("a83040")
    p1 = icon.km(lambda k, d: _bit(k, d, 15, 14, 10, 3, 3, -1), st)
    _light_bit(icon, p1, st, -1, 14, "ff8a9a")
    p2 = icon.km(lambda k, d: _bit(k, d, 15, 12, 9, 3, 2, 1), st)
    _light_bit(icon, p2, st, 1, 12, "ff8a9a")
    for (k, d) in ((14, -6), (15, -7), (16, -8), (15, 6), (16, 7)):
        _recolour(icon, k, d, "5a0a18")
    icon.km(lambda k, d: 11 <= k <= 19 and abs(d) <= 1, ramp(GOLD))
    icon.km(lambda k, d: 20 <= k <= 23 and abs(d) <= 1.6, st)
    grip(icon, ramp(DARK_LEATHER), -25, -16, 1, wrap=ramp(HEART_DARK)[2])
    pommel(icon, ramp(GOLD), -27, 1.4)
    return icon


@item("reaver")
def reaver():
    # A raider's axe: a dark iron head with a hooked beard, a bright edge
    # and a spike on the back, a black haft wound with iron bands.
    icon = Icon()
    _shaft(icon, -25, 21, DARK_WOOD)
    st = ramp(DARK_IRON)
    p = icon.km(lambda k, d: _bit(k, d, 14, 15, 9, 3, 6, -1), st)
    _light_bit(icon, p, st, -1, 15, STEEL)
    icon.km(lambda k, d: 13 <= k <= 17 and 1 <= d <= 8 - abs(k - 15) * 2, ramp(STEEL))
    icon.km(lambda k, d: 11 <= k <= 19 and abs(d) <= 1, ramp("3a3a44"))
    for k in (-2, 4):
        icon.km(lambda kk, d, k=k: kk == k and abs(d) <= 1, ramp(IRON))
    grip(icon, ramp("3a2a22"), -25, -16, 1, wrap=ramp(IRON)[3])
    return icon


# ----------------------------------------------------------------- polearms

@item("spear")
def spear():
    # A hunting spear: a long leaf-shaped head with a raised midrib, a
    # socket bound with cord, a plain ash shaft.
    icon = Icon()
    _shaft(icon, -27, 11, WOOD)
    st = ramp(STEEL)

    def leaf(k, d):
        if not 10 <= k <= 27:
            return False
        t = (k - 10) / 17
        w = 3.3 * math.sin(math.pi * min(t * 1.4, 1.0) * 0.5) * (1 - t) ** 0.4 * 1.4
        return abs(d) <= max(w, 0.4)
    p = icon.km(leaf, st)
    across(icon, p, st)
    for k in range(12, 24):
        _recolour(icon, k, 0 if k % 2 == 0 else -1, st[1])
    icon.km(lambda k, d: 7 <= k <= 10 and abs(d) <= 1.6, ramp(IRON))
    for k in (8, 9):
        _recolour(icon, k, -1 + (k % 2), "d8c8a0")
    return icon


@item("heartpiercer")
def heartpiercer():
    # A barbed spear of heart-red steel: a narrow piercing head with two
    # swept-back barbs, a dark haft, a red tassel streaming from the socket.
    icon = Icon()
    _shaft(icon, -27, 11, DARK_WOOD)
    st = ramp(HEART)
    p = icon.km(lambda k, d: 11 <= k <= 28 and abs(d) <= 2.2 * (28 - k) / 17 + 0.4, st)
    across(icon, p, st)
    for s in (-1, 1):
        icon.km(lambda k, d, s=s: 9 <= k <= 15 and 2 <= d * s <= 2 + (15 - k) * 0.7 and d * s <= 6, st)
    icon.km(lambda k, d: 8 <= k <= 11 and abs(d) <= 1.6, ramp(GOLD))
    tassel = ramp(HEART_DARK)
    icon.km(lambda k, d: 2 <= k <= 8 and 2 <= d <= 3 + (8 - k) * 0.4, tassel)
    for k in range(13, 25, 2):
        _recolour(icon, k, 0 if k % 2 == 0 else -1, "ffb0b8")
    return icon


@item("sunfang")
def sunfang():
    # A ceremonial gold spear: a broad bright head with a gold sun disc at
    # its base, rays round it, a pale shaft and a red tassel.
    icon = Icon()
    _shaft(icon, -27, 7, PALE_WOOD)
    st = ramp(GOLD)
    p = icon.km(lambda k, d: 12 <= k <= 28 and abs(d) <= 3.0 * math.sin(math.pi * (28 - k) / 32) + 0.4, st)
    across(icon, p, st)
    for a in range(8):
        ang = a / 8 * math.tau
        _px(icon, round(9 + math.cos(ang) * 5), round(math.sin(ang) * 5), "ffe890")
    icon.km(lambda k, d: (k - 9) ** 2 + d * d <= 10, ramp("f0c040"))
    icon.km(lambda k, d: (k - 9) ** 2 + d * d <= 3, ramp("fff0b0"))
    icon.km(lambda k, d: 0 <= k <= 5 and 2 <= d <= 4, ramp(CLOTH_RED))
    return icon


@item("halberd")
def halberd():
    # A guard's halberd: a crescent axe blade, a hooked back spike, a long
    # top spike, a gold collar, tassel-free dark shaft with iron strips.
    icon = Icon()
    _shaft(icon, -27, 20, DARK_WOOD)
    st = ramp(STEEL)

    def crescent(k, d):
        if not 7 <= k <= 19:
            return False
        reach = 4 + 6 * max(0.0, 1 - ((k - 13) / 6.2) ** 2) ** 0.7
        inner = 2 + 3 * max(0.0, 1 - ((k - 13) / 4) ** 2)
        return -reach <= d <= -1 and not (d < -inner - 3 and 11 <= k <= 15 and False)
    p = icon.km(crescent, st)
    _light_bit(icon, p, st, -1, 9)
    icon.km(lambda k, d: 10 <= k <= 14 and 1 <= d <= 5 - (k - 10) * 0.8, st)
    sp = icon.km(lambda k, d: 19 <= k <= 29 and abs(d) <= 1.8 * (29 - k) / 10 + 0.2, st)
    across(icon, sp, st)
    icon.km(lambda k, d: 15 <= k <= 18 and abs(d) <= 1, ramp(GOLD))
    for k in (-10, 0):
        icon.km(lambda kk, d, k=k: k <= kk <= k + 1 and abs(d) <= 1, ramp(IRON))
    return icon


@item("club")
def club():
    # A knotty oak cudgel thickening to a heavy end studded with iron
    # nails, a leather-wrapped handle.
    icon = Icon()
    w = ramp("8a5a34")

    def body(k, d):
        if not -24 <= k <= 22:
            return False
        width = 1.0 + 3.4 * max(0.0, (k + 8) / 30) ** 1.2
        if k > 18:
            width *= (22 - k) / 4 + 0.3
        return abs(d) <= width
    p = icon.km(body, w)
    across(icon, p, w)
    for (k, d) in ((4, -1), (11, 2), (13, -2)):
        _recolour(icon, k, d, w[4])
        _recolour(icon, k + 1, d + 1, w[3])
    for (k, d) in ((7, -3), (12, 3), (16, -3), (9, 2), (18, 1), (15, 0)):
        p0 = at(k, d) or at(k + 1, d)
        if p0 and p0 in icon.colour:
            icon.colour[p0] = (210, 214, 224)
    grip(icon, ramp(LEATHER), -24, -16, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


# ----------------------------------------------------------------- staves

@item("staff")
def staff():
    # An apprentice's staff: a straight wooden staff whose head splits into
    # three tines holding a pale blue crystal orb.
    icon = Icon()
    _shaft(icon, -27, 13, WOOD)
    wd = ramp(WOOD)
    for s in (-1, 1):
        icon.km(lambda k, d, s=s: 13 <= k <= 22 and abs(d - s * (3.4 - abs(k - 18) * 0.25)) <= 0.7, wd)
    icon.km(lambda k, d: (k - 19) ** 2 * 0.6 + d * d * 0.6 <= 7, ramp(MITHRIL))
    _recolour(icon, 17, -1, WHITE)
    _recolour(icon, 18, -1, ramp(MITHRIL)[0])
    return icon


@item("altar_staff")
def altar_staff():
    # A priest's staff from the Altar of Magic: pale wood, a gold cage of
    # four ribs round a white-violet orb, a gold ring below.
    icon = Icon()
    _shaft(icon, -27, 13, PALE_WOOD)
    icon.km(lambda k, d: (k - 20) ** 2 * 0.6 + d * d * 0.6 <= 10, ramp("f0e0ff"))
    g = ramp(GOLD)
    icon.km(lambda k, d: 13 <= k <= 15 and abs(d) <= 4, g)
    icon.km(lambda k, d: 15 <= k <= 25 and abs(abs(d) - 4.2 + max(0, k - 22) * 0.9) <= 0.6, g)
    icon.km(lambda k, d: 25 <= k <= 27 and abs(d) <= 1, g)
    icon.km(lambda k, d: -2 <= k <= -1 and abs(d) <= 1.6, g)
    _recolour(icon, 19, -1, WHITE)
    icon.sparkle(*near(23, -6))
    return icon


@item("ember_staff")
def ember_staff():
    # A charred black staff whose head is a split ember: a glowing orange
    # coal held in blackened prongs, flames rising from it.
    icon = Icon()
    _shaft(icon, -27, 14, DARK_WOOD)
    wd = ramp("3a2a22")
    for s in (-1, 1):
        icon.km(lambda k, d, s=s: 13 <= k <= 21 and abs(d - s * (3 - abs(k - 17) * 0.3)) <= 0.7, wd)
    icon.km(lambda k, d: (k - 18) ** 2 * 0.6 + d * d * 0.6 <= 7, ramp(EMBER))
    icon.km(lambda k, d: (k - 18) ** 2 + d * d <= 2, ramp("ffe080"))
    fl = [hex_rgb(c) for c in ("ffe070", "ffa040", "ff6a2a")]
    for (k, d, n) in ((22, -1, 1), (23, 0, 0), (24, -1, 1), (25, 0, 0), (26, -1, 1), (22, 1, 2), (24, 1, 2), (27, 0, 0), (21, -2, 2)):
        _px(icon, k, d, fl[n], outline=False)
    for k in (-20, -10, 0):
        _recolour(icon, k, -1 + (k % 2), "ff8a3a")
    return icon


@item("wispkeeper")
def wispkeeper():
    # A grey-green staff with a silver crescent on top cradling a mint-green
    # wisp, two small wisps circling it.
    icon = Icon()
    _shaft(icon, -27, 14, "6a8a7a")
    sv = ramp(SILVER)
    icon.km(lambda k, d: 2.6 <= math.hypot((k - 20) * 0.9, d) <= 4.6 and k <= 21 + abs(d) * 0.3, sv)
    icon.km(lambda k, d: (k - 20) ** 2 * 0.7 + d * d * 0.7 <= 4, ramp("8affd0"))
    _recolour(icon, 20, 0, WHITE)
    for (k, d) in ((25, -4), (24, 5), (16, -7)):
        _px(icon, k, d, "c8ffe8", outline=False)
    _px(icon, 26, -5, "8affd0", outline=False)
    return icon


# ----------------------------------------------------------------- bows

def _bow_limb(icon, tones, span, depth, thick_mid=2.0, tip=1.0):
    def limb(k, d):
        if abs(k) > span:
            return False
        t = k / span
        centre = -depth * (1 - t * t)
        th = thick_mid - (thick_mid - tip) * abs(t)
        return abs(d - centre) <= th
    p = icon.km(limb, tones)
    across(icon, p, tones, lambda k: -depth * (1 - (k / span) ** 2))
    return p


@item("bow")
def bow():
    # A hunter's longbow held upright on the diagonal: a curved yew stave,
    # a thin waxed string, a leather grip, horn nocks at the tips.
    icon = Icon()
    for k in range(-21, 22):
        _px(icon, k, 4, "b8a888", outline=False)
    _bow_limb(icon, ramp(WOOD), 22, 8, 2.2)
    icon.km(lambda k, d: abs(k) <= 2 and abs(d + 8) <= 1.8, ramp(LEATHER))
    for k in (-22, 22):
        icon.km(lambda kk, d, k=k: abs(kk - k) <= 1 and abs(d - 0.5) <= 1.2, ramp(BONE))
    return icon


@item("heartstring")
def heartstring():
    # A recurve of dark red wood with gold-capped tips that curl back, a
    # thin pink string, a heart-shaped grip plate.
    icon = Icon()
    for k in range(-20, 21):
        _px(icon, k, 3, "e07a8a", outline=False)
    _bow_limb(icon, ramp("a83040"), 21, 8, 2.2)
    g = ramp(GOLD)
    for s in (-1, 1):
        icon.km(lambda k, d, s=s: abs(k - s * 22) <= 1.2 and -1 <= d <= 3, g)
    icon.km(lambda k, d: (abs(k) - 1.2) ** 2 + (d + 9) ** 2 * 0.8 <= 3 or (abs(k) <= 2 and -8 <= d + 9 <= -0 and abs(k) <= (d + 11) * 0.8), ramp(HEART))
    return icon


@item("splitshot")
def splitshot():
    # A dark horn-backed recurve with two arrows nocked side by side, for
    # loosing both at once: steel tips on the stave, steel arrowheads, red
    # fletching.
    icon = Icon()
    for k in range(-20, 21):
        _px(icon, k, 4, "b8a888", outline=False)
    shaft = ramp(PALE_WOOD)
    for kc in (-4, 4):
        icon.km(lambda k, d, kc=kc: k == kc and -12 <= d <= 7, shaft, gradient=0.0)
    _bow_limb(icon, ramp(DARK_WOOD), 22, 8, 2.0)
    for k in (-22, 22):
        icon.km(lambda kk, d, k=k: abs(kk - k) <= 1 and abs(d - 0.5) <= 1.2, ramp(STEEL))
    icon.km(lambda k, d: abs(k) <= 2 and abs(d + 8) <= 1.8, ramp(LEATHER))
    for kc in (-4, 4):
        # broad steel heads past the stave, pale goose fletching at the string
        icon.km(lambda k, d, kc=kc: -17 <= d <= -11 and abs(k - kc) <= min(d + 17, 4) * 0.6, ramp(IRON))
        icon.km(lambda k, d, kc=kc: 3 <= d <= 7 and 0 < abs(k - kc) <= 1.2, ramp(BONE))
    return icon


@item("fishing_rod")
def fishing_rod():
    # A bent cane rod with a reel near the grip, a line hanging from the
    # tip to a red and white float.
    icon = Icon()
    p = icon.km(lambda k, d: -25 <= k <= 22 and abs(d + 3 * ((k + 25) / 47) ** 2) <= (1.2 if k < 0 else 0.6), ramp(PALE_WOOD))
    for k in (-8, 4, 14):
        icon.km(lambda kk, d, k=k: kk == k and abs(d + 3 * ((k + 25) / 47) ** 2) <= 1.2, ramp(WOOD))
    grip(icon, ramp(DARK_LEATHER), -25, -17, 1, wrap=ramp(LEATHER)[1])
    icon.km(lambda k, d: (k + 13) ** 2 + (d - 2.5) ** 2 <= 4, ramp(IRON))
    _recolour(icon, -13, 3, "3a3a44")
    tip = at(22, -3) or at(22, -4)
    x, y = tip
    for yy in range(y + 1, y + 14):
        icon.put(x, yy, (232, 228, 216), part=False)
        icon.no_outline.add((x, yy))
    icon.ellipse((x - 2, y + 14, x + 2, y + 18), ramp(CLOTH_RED))
    for xx in range(x - 2, x + 3):
        if (xx, y + 17) in icon.colour:
            icon.colour[(xx, y + 17)] = (240, 236, 228)
    return icon
