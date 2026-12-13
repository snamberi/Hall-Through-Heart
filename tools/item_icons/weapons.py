"""Weapons, each drawn by its own routine with hand-placed light (hand.py).
They lie on the diagonal from the grip at the lower left to the point at
the upper right: row y's axis pixel is x = 31 - y.

Blades are two planes, the upper-left plane lit with a bright ridge down
the middle, the lower-right plane in shade; hafts are two pixels of wood,
lit on the left; heads, guards and pommels are their own parts.
"""
import math

from icon_kit import Icon
from item_icons import item
from hand import (H, part, paint, ell, poly, line, lit, run, runpart, axis_at, guard, blob, _blade, _grip, _haft, _uv, _at,
                  _local, _axe_head, STEEL, IRON, DARKSTEEL, GOLDC, WOODC, DARKWOODC, PALEWOODC, LEATHERC)

SILVERC = ("e6ecf4", "ffffff", "b4bccc", "7c8498")
NAVYC = ("4a5a8a", "6a7aaa", "34406a", "222a4a")
BONEC = ("f4ead0", "fffaf0", "d8c8a0", "a8946a")


def _sparkle(icon, x, y):
    icon.sparkle(x, y)


# ----------------------------------------------------------------- swords

@item("sword")
def sword():
    # The plain arming sword: bright steel with a dark fuller, a two-plane
    # blade with a bright ridge, a brass cross, a wrapped grip and a round
    # brass pommel.
    icon = Icon()
    _blade(icon, "c4ccd8", STEEL, 1, 19, 4,
           tweak=lambda x, y, o, w, c: "7a869c" if 9 <= y <= 18 and o == 1 else c)
    guard(icon, "e8bc4a", 20, 2, GOLDC[0:1] + GOLDC[2:4])
    part(icon, {(11, 20), (12, 20), (11, 21), (12, 21)}, "e03048",
         {(11, 20): "ff9aa0", (12, 20): "e03048", (11, 21): "e03048", (12, 21): "9a1830"})
    _grip(icon, 22, 26)
    blob(icon, "e8bc4a", 3.5, 27.5, 1.7, ("fff0b0",) + GOLDC[0:1] + GOLDC[2:4])
    icon.put(29, 1, H("ffffff"))
    return icon


@item("dark_sword")
def dark_sword():
    # Void-forged: a black-violet blade with a saw-toothed back edge and a
    # glowing violet seam, a guard of two swept bat wings, a violet eye.
    icon = Icon()
    pieces = _blade(icon, "4a3a5e", DARKSTEEL, 1, 19, 5,
                    tweak=lambda x, y, o, w, c: "c890ff" if o == 1 and 5 <= y <= 18 else c)
    # saw teeth along the shaded back edge
    for y in range(5, 18, 3):
        x = 31 - y + 3
        part(icon, {(x, y), (x + 1, y - 1)}, "4a3a5e", {(x, y): "4c4462", (x + 1, y - 1): "2e2840"})
    wings = {}
    for t in range(-3, 4):
        cx, cy = axis_at(20)
        wings[(cx + t, cy + t)] = "6e5a8a" if t < 0 else "3e3258"
        if abs(t) >= 2:
            sweep = (cx + t + (1 if t > 0 else -1), cy + t - 1)
            wings[sweep] = "8a74a8" if t < 0 else "4c4462"
    part(icon, set(wings), "4a3a5e", wings)
    part(icon, {(11, 20), (12, 20)}, "a050e0", {(11, 20): "f0d8ff", (12, 20): "a050e0"})
    _grip(icon, 22, 26, ("5a4a70", "7a6a90", "3e3258", "2a2040"), "4a3a5e")
    blob(icon, "a050e0", 3.5, 27.5, 1.6, ("f0d8ff", "c890ff", "8a40c8", "5a2890"))
    return icon


@item("flame_sword")
def flame_sword():
    # A wavy flamberge heated orange to the edge, flames licking up its
    # back, a red-wrapped grip and a gold sun guard.
    icon = Icon()
    cols = ("ffc860", "fff0b0", "f07a2a", "b83a1a")
    pieces = {}
    for y in range(1, 20):
        k = y - 1
        w = 4 if k >= 3 else k + 1
        wave = 1 if (y // 3) % 2 == 0 and y > 4 else 0
        c = 31 - y + wave
        for o in range(w):
            pieces[(c - w // 2 + o, y)] = (o, w)
    runpart(icon, "f08a3a", pieces, cols)
    flames = {}
    for y in range(4, 18, 3):
        x = max(px for (px, py) in pieces if py == y) + 1
        flames[(x, y)] = "ffe070"
        flames[(x + 1, y - 1)] = "ff9a3a"
        flames[(x, y - 1)] = "ffb84a"
    for p, c in flames.items():
        if p not in pieces:
            icon.put(*p, H(c), part=False)
    guard(icon, "e8bc4a", 20, 2, ("f6d870", "e0a838", "a86a20"), curl=0)
    blob(icon, "e8bc4a", 11.5, 20.5, 1.8, ("fff0b0", "ffd060", "f0a030", "b86a18"))
    _grip(icon, 22, 26, ("d84848", "f07070", "a82830", "6e1820"), "b8404a")
    blob(icon, "e8bc4a", 3.5, 27.5, 1.5, ("fff0b0",) + GOLDC[0:1] + GOLDC[2:4])
    return icon


@item("frost_sword")
def frost_sword():
    # Ice-blue steel with crystals grown along its edge, a silver guard
    # bent up like icicles, a navy grip and a frost-gem pommel.
    icon = Icon()
    cols = ("bfe6f8", "ffffff", "7ec0e6", "4a88b8")
    pieces = _blade(icon, "9ad8f0", cols, 1, 19, 4)
    crystals = {}
    for y in (6, 10, 14):
        x = min(px for (px, py) in pieces if py == y) - 1
        crystals.update({(x, y): "e8f8ff", (x - 1, y - 1): "ffffff", (x, y - 1): "bfe6f8", (x - 1, y): "9ad0ec"})
    part(icon, set(crystals), "9ad8f0", crystals)
    g = guard(icon, "e0e6ee", 20, 2, ("ffffff", "c8d0dc", "8a94a8"), curl=0)
    part(icon, {(7, 15), (6, 14), (16, 23), (17, 22)}, "e0e6ee",
         {(7, 15): "e6ecf4", (6, 14): "ffffff", (16, 23): "b4bccc", (17, 22): "e6ecf4"})
    _grip(icon, 22, 26, NAVYC, "2e3a5a")
    blob(icon, "9ad8f0", 3.5, 27.5, 1.7, ("ffffff", "bfe6f8", "7ec0e6", "4a88b8"))
    return icon


@item("ninefold_blade")
def ninefold_blade():
    # The mythic sword: a broad pale blade with nine gold marks down its
    # fuller, a winged gold guard set with a heart-red stone, a red grip.
    icon = Icon()
    cols = ("e8e4f4", "ffffff", "b4aed0", "7e7898")

    def marks(x, y, o, w, c):
        if o == 2 and 3 <= y <= 19 and y % 2 == 1:
            return "f0c040"
        return c
    _blade(icon, "e0d8f0", cols, 1, 19, 5, tweak=marks)
    wings = {}
    cx, cy = axis_at(21)
    for t in range(-3, 4):
        wings[(cx + t, cy + t)] = "f6d870" if t < 1 else "e0a838"
        wings[(cx + t + 1, cy + t)] = "e0a838" if t < 1 else "a86a20"
    for t in (-3, 3):
        up = (cx + t - 1, cy + t - 1) if t < 0 else (cx + t + 2, cy + t + 1)
        wings[up] = "f6d870" if t < 0 else "a86a20"
    part(icon, set(wings), "e8bc4a", wings)
    blob(icon, "d83a4c", 10.5, 21.5, 1.7, ("ffd0d4", "ff6a7a", "d83a4c", "8a1830"))
    _grip(icon, 23, 27, ("d84858", "f07080", "a82838", "6e1828"), "d83a4c")
    blob(icon, "e8bc4a", 2.5, 29, 1.5, ("fff0b0",) + GOLDC[0:1] + GOLDC[2:4])
    return icon


@item("stormcaller")
def stormcaller():
    # A blue-grey blade with a forked lightning bolt down its middle, a
    # guard swept back like wings, a navy grip, a pale yellow spark stone.
    icon = Icon()
    cols = ("b8c4dc", "dce6f6", "7e8cae", "4e5a7e")
    bolt = {(25, 4), (24, 6), (23, 6), (22, 8), (21, 10), (20, 10), (19, 12), (18, 14), (17, 14), (16, 16)}
    _blade(icon, "8a9ac0", cols, 1, 19, 4,
           tweak=lambda x, y, o, w, c: "fff6a0" if (x, y) in bolt or (x - 1, y) in bolt and o == 1 else c)
    wings = {}
    cx, cy = axis_at(20)
    for t in range(-3, 4):
        wings[(cx + t, cy + t)] = "c8d0e8" if t < 1 else "8a94b4"
        if abs(t) >= 2:
            wings[(cx + t + (1 if t > 0 else -1), cy + t - (1 if t < 0 else -1))] = "e6ecf4" if t < 0 else "6a7494"
    part(icon, set(wings), "e0e6ee", wings)
    blob(icon, "f0e070", 11.5, 20.5, 1.6, ("ffffff", "fff6a0", "f0d040", "b09020"))
    _grip(icon, 22, 26, NAVYC, "2e3a5a")
    blob(icon, "e0e6ee", 3.5, 27.5, 1.5, SILVERC[1:2] + SILVERC[0:1] + SILVERC[2:4])
    _sparkle(icon, 28, 3)
    return icon


@item("greatsword")
def greatsword():
    # A long two-hander: a wide blade, a plain square ricasso above a long
    # straight cross, a long leather grip and a heavy iron pommel.
    icon = Icon()
    _blade(icon, "c4ccd8", STEEL, 1, 17, 6, tipn=4,
           tweak=lambda x, y, o, w, c: "7a869c" if 6 <= y <= 15 and o == 2 else c)
    ric = run(16, 18, 4)
    runpart(icon, "8e96a4", ric, IRON)
    guard(icon, "5a5e6c", 19, 3, ("a8b0bc", "7a8292", "525a6a"), curl=0)
    _grip(icon, 21, 27, ("8a5a32", "a8744a", "6a4428", "4a2e1a"), "5a3a26")
    blob(icon, "8e96a4", 3, 29, 1.9, ("eef2f8", "c8d0dc", "8e96a4", "5a6070"))
    icon.put(29, 1, H("ffffff"))
    return icon


@item("executioner")
def executioner():
    # A broad flat-ended headsman's blade with no point, nicked along the
    # edge, a hole through its end, a plain iron bar and a black grip.
    icon = Icon()
    cols = ("b0b8c6", "d8dee8", "828a9c", "565e70")
    pieces = run(2, 18, 7)
    hole = {(25, 5), (26, 5), (25, 6), (26, 6)}
    nicks = {(22, 6), (18, 10), (13, 15)}
    for p in hole | nicks:
        pieces.pop(p, None)
    runpart(icon, "a0a8b6", pieces, cols)
    paint(icon, [(x, 2) for x in range(26, 33)], "d8dee8")
    for (x, y) in hole:
        for n in ((x + 1, y), (x, y + 1)):
            if n in pieces and n not in hole:
                icon.colour[n] = H("565e70")
    guard(icon, "5a5e6c", 19, 2, ("8e96a4", "6a7080", "464c5a"), curl=0)
    _grip(icon, 21, 27, ("4a4250", "625a6a", "342e3a", "221e28"), "3a3440")
    blob(icon, "5a5e6c", 3, 29, 1.6, ("c8d0dc", "8e96a4", "6a7080", "464c5a"))
    return icon


@item("pulsebrand")
def pulsebrand():
    # A two-hander of the Heartbound: a pinkish blade with red veins
    # branching from its middle, a guard of two heart lobes, a glowing
    # heart-red stone.
    icon = Icon()
    cols = ("f4d4d8", "fff0f2", "d8a4b0", "a87080")
    veins = {(24, 6), (23, 7), (22, 8), (20, 10), (19, 11), (18, 12), (16, 14), (15, 15), (21, 8), (17, 12)}
    _blade(icon, "e8b8c0", cols, 1, 18, 5,
           tweak=lambda x, y, o, w, c: "d83a4c" if (x, y) in veins else c)
    lobes = ell(9, 18.5, 1.9, 1.6) | ell(13, 22.5, 1.6, 1.9)

    def lt(x, y):
        v = lit(x, y, 11, 20.5, 5, 5)
        return "ff7a86" if v > 0.3 else "d83a4c" if v > -0.3 else "8a1830"
    part(icon, lobes, "d83a4c", lt)
    blob(icon, "d83a4c", 11, 20.5, 1.8, ("ffffff", "ffb0b8", "ff4a5e", "b01e34"))
    _grip(icon, 22, 27, ("8a2a38", "a84050", "6a1a28", "4a101c"), "6e1a2a")
    blob(icon, "e8bc4a", 3, 29, 1.5, ("fff0b0",) + GOLDC[0:1] + GOLDC[2:4])
    return icon


@item("katana")
def katana():
    # A long curved single edge with a white temper line, a round dark
    # guard, a white-wrapped grip with dark diamonds, and no pommel knob.
    icon = Icon()
    pieces = {}
    for y in range(1, 20):
        k = y - 1
        w = 3 if k >= 2 else k + 1
        bend = round(2.2 * math.sin(math.pi * (y - 1) / 19.0))
        c = 31 - y - bend
        for o in range(w):
            pieces[(c - 1 + o, y)] = (o, w)

    def tone(x, y):
        o, w = pieces[(x, y)]
        if w < 3:
            return "e6ecf4" if o == 0 else "8e98aa"
        return ("ffffff", "c8d0dc", "7c8498")[o]
    part(icon, set(pieces), "c4ccd8", tone)
    tsuba = ell(11.5, 20.5, 1.8, 1.8)
    part(icon, tsuba, "a87a3a", lambda x, y: "e0b060" if lit(x, y, 11.5, 20.5, 1.8, 1.8) > 0.3 else "a87a3a" if lit(x, y, 11.5, 20.5, 1.8, 1.8) > -0.4 else "6a4a22")
    gr = run(22, 28, 2)
    part(icon, set(gr), "e8e4dc",
         lambda x, y: "2e2a38" if (x + y) % 3 == 0 and gr[(x, y)][0] == (y % 2) else "f0ece4" if gr[(x, y)][0] == 0 else "c8c2b4")
    return icon


@item("dagger")
def dagger():
    # A short double-edged dagger: a leaf blade, a straight short cross, a
    # ribbed grip, a pommel like a ring.
    icon = Icon()
    _blade(icon, "c4ccd8", STEEL, 6, 19, 4, tipn=3)
    guard(icon, "8e96a4", 20, 2, ("c8d0dc", "8e96a4", "5a6070"), curl=0)
    _grip(icon, 22, 25, ("6a4428", "8a5a34", "4a2e1a", "3a2416"), "5e3e26")
    ring = {(x, y) for y in range(24, 31) for x in range(1, 8) if 1.4 <= math.hypot(x - 4, y - 27.2) <= 2.9}
    part(icon, ring, "8e96a4", lambda x, y: "dce2ea" if lit(x, y, 4, 27.2, 3, 3) > 0.25 else "8e96a4" if lit(x, y, 4, 27.2, 3, 3) > -0.4 else "5a6070")
    icon.put(25, 6, H("ffffff"))
    return icon


@item("fang")
def fang():
    # A knife made from a great beast's fang: a curved ivory tooth for the
    # blade, the root wrapped in hide and lashed with cord.
    icon = Icon()
    pieces = {}
    for y in range(3, 21):
        k = y - 3
        w = 4 if k >= 4 else max(1, k)
        bend = round(4.5 * ((20 - y) / 17.0) ** 1.3)
        c = 31 - y - bend
        for o in range(w):
            pieces[(c - w // 2 + o, y)] = (o, w)
    runpart(icon, "ece0c4", pieces, BONEC)
    _grip(icon, 21, 27, ("9a7a58", "b89470", "7a5a3c", "4e3622"), "8e6a48", wrap="c8b088")
    blob(icon, "8e6a48", 3.5, 28.5, 1.5, ("d8b890", "b08a60", "8a6a46", "5e4428"))
    return icon


@item("frostbite")
def frostbite():
    # A dagger of clear ice: pale glass-blue with a darker core, three
    # sharp crystals for a guard, a navy grip with a silver cap.
    icon = Icon()
    cols = ("d4f0fc", "ffffff", "8ccce8", "5a9cc8")
    _blade(icon, "9ad8f0", cols, 6, 19, 4, tipn=4,
           tweak=lambda x, y, o, w, c: "6ab0d8" if o == 2 and 9 <= y <= 18 else c)
    crys = {}
    for (x, y, h) in ((8, 17, 3), (12, 19, 3), (15, 23, 3)):
        for i in range(h):
            crys[(x - i, y - i)] = "ffffff" if i == h - 1 else "bfe6f8"
            crys[(x - i + 1, y - i)] = "7ec0e6"
    part(icon, set(crys), "9ad8f0", crys)
    _grip(icon, 22, 26, NAVYC, "2e3a5a")
    blob(icon, "e0e6ee", 3.5, 27.5, 1.5, SILVERC[1:2] + SILVERC[0:1] + SILVERC[2:4])
    _sparkle(icon, 26, 4)
    return icon


# ----------------------------------------------------------------- axes

@item("axe")
def axe():
    # A woodsman's bearded axe: a long ash haft, a steel head with a bright
    # ground edge, an iron collar where it is wedged, a leather grip.
    icon = Icon()
    _haft(icon, 4, 29)
    _axe_head(icon, "c4ccd8", STEEL, 8, 10, 5.5, 2.2, beard=2.5, side=-1, edge_c="f4f8ff")
    collar = run(6, 12, 3, 0)
    runpart(icon, "5a5e6c", collar, ("8e96a4", "a8b0bc", "5a6070", "3e4250"))
    _grip(icon, 23, 29)
    return icon


@item("bloodthirst")
def bloodthirst():
    # A double-bitted war axe in blood-red steel, its edges pale pink where
    # honed, a blood groove, a gold band, a dark red haft.
    icon = Icon()
    _haft(icon, 3, 29, ("7a3a3a", "9a5050", "5a2428", "3a1418"), "6e2a2a")
    cols = ("e8606a", "ffc0c8", "b83040", "7a1828")
    _axe_head(icon, "c83040", cols, 9, 9, 5.5, 2.2, beard=1.0, side=1, edge_c="ffd0d4")
    _axe_head(icon, "c83040", cols, 9, 7, 4.5, 2.0, beard=1.0, side=-1, edge_c="ffd0d4")
    band = run(7, 11, 3)
    runpart(icon, "e8bc4a", band, GOLDC)
    _grip(icon, 23, 29, ("4a2a2a", "6a3a3a", "341c1c", "220e10"), "3a2020")
    return icon


@item("reaver")
def reaver():
    # A raider's axe: a dark iron head with a hooked beard, a bright edge
    # and a spike on the back, a black haft wound with iron bands.
    icon = Icon()
    _haft(icon, 3, 29, ("5a4e4a", "6e625c", "3e3430", "2a2220"), "3a2a2a", grain=False)
    for y in (14, 18, 22):
        paint(icon, [(31 - y - 1, y), (31 - y, y)], "8e96a4")
    _axe_head(icon, "5a5e6c", ("8e96a4", "e4e8f0", "5a6070", "3a3e4c"), 8, 10, 5.0, 2.4, beard=4.0, side=-1, edge_c="e4e8f0")
    p, u, v = _uv(*axis_at(8))
    spike = poly([_at(p, u, v, 0, 1.6), _at(p, u, v, 6, 0), _at(p, u, v, 0, -1.6)])
    part(icon, spike, "5a5e6c", lambda x, y: "8e96a4" if _local(p, u, v, x, y)[1] > 0 else "3a3e4c")
    _grip(icon, 24, 29, ("3e3430", "5a4e4a", "2a2220", "1c1614"), "3a2a2a")
    return icon


# ----------------------------------------------------------------- polearms

def _leaf(icon, y_tip, y_base, w, base="c4ccd8", cols=STEEL):
    """A leaf-shaped spearhead: widest two-thirds of the way down, a raised
    midrib catching the light."""
    span = y_base - y_tip

    def width(y):
        t = (y - y_tip) / span
        return max(1, round(w * math.sin(math.pi * min(t * 0.8 + 0.05, 1.0)) ** 0.8))
    pieces = run(y_tip, y_base, width)
    runpart(icon, base, pieces, cols)
    return pieces


def _shaft(icon, y0, y1, cols=WOODC, base="9a6a40"):
    return _haft(icon, y0, y1, cols, base)


@item("spear")
def spear():
    # A hunting spear: a long leaf-shaped head with a raised midrib, a
    # socket bound with cord, a plain ash shaft.
    icon = Icon()
    _shaft(icon, 9, 30, PALEWOODC, "c8b282")
    _leaf(icon, 1, 11, 5)
    sock = run(10, 12, 3)
    runpart(icon, "8e96a4", sock, IRON)
    for y in (11,):
        paint(icon, [p for p in sock if p[1] == y], "c8a870")
    icon.put(29, 1, H("ffffff"))
    return icon


@item("heartpiercer")
def heartpiercer():
    # A barbed spear of heart-red steel: a narrow piercing head with two
    # swept-back barbs, a dark haft, a red tassel streaming from the socket.
    icon = Icon()
    _shaft(icon, 10, 30, DARKWOODC, "5e3e26")
    cols = ("f06070", "ffc0c8", "c02c40", "801828")
    _blade(icon, "d83a4c", cols, 1, 10, 3, tipn=4)
    barbs = {}
    for (x, y), c in (((21, 7), "f06070"), ((20, 7), "ffc0c8"), ((19, 8), "f06070"), ((24, 10), "c02c40"), ((25, 11), "801828"), ((25, 10), "c02c40")):
        barbs[(x, y)] = c
    part(icon, set(barbs), "d83a4c", barbs)
    sock = run(11, 12, 3)
    runpart(icon, "e8bc4a", sock, GOLDC)
    tassel = {(18, 14), (17, 15), (18, 15), (16, 16), (17, 16), (16, 17), (15, 18), (17, 18)}
    part(icon, tassel, "d83a4c", lambda x, y: "ff6a7a" if x + y < 33 else "a82030")
    return icon


@item("sunfang")
def sunfang():
    # A ceremonial gold spear: a broad bright head with a gold sun disc at
    # its base, rays round it, a pale shaft and a red tassel.
    icon = Icon()
    _shaft(icon, 12, 30, PALEWOODC, "c8b282")
    _blade(icon, "e8bc4a", ("ffe080", "fffbe0", "f0b838", "b07820"), 1, 10, 4, tipn=4)
    sun = ell(19.5, 11.5, 2.8, 2.8)
    part(icon, sun, "e8bc4a", lambda x, y: "fff0b0" if lit(x, y, 19.5, 11.5, 2.8, 2.8) > 0.3 else "f0b838" if lit(x, y, 19.5, 11.5, 2.8, 2.8) > -0.4 else "a86a20")
    icon.put(19, 11, H("d83a4c"))
    for (x, y) in ((15, 11), (19, 7), (23, 12), (20, 16), (16, 8), (23, 8), (16, 15)):
        icon.put(x, y, H("ffe080"), part=False)
        icon.no_outline.add((x, y))
    tassel = {(15, 16), (14, 17), (15, 17), (13, 18), (14, 18), (13, 19)}
    part(icon, tassel, "b8404a", lambda x, y: "e06060" if x + y < 32 else "8a2030")
    return icon


@item("halberd")
def halberd():
    # A guard's halberd: a crescent axe blade, a hooked back spike, a long
    # top spike, a gold collar, a dark shaft with iron strips.
    icon = Icon()
    _shaft(icon, 9, 30, DARKWOODC, "5e3e26")
    for y in (16, 22):
        paint(icon, [(31 - y - 1, y), (31 - y, y)], "8e96a4")
    _blade(icon, "c4ccd8", STEEL, 1, 8, 3, tipn=3)
    _axe_head(icon, "c4ccd8", STEEL, 10, 8, 5.0, 2.0, beard=1.5, side=-1, edge_c="f4f8ff")
    p, u, v = _uv(*axis_at(10))
    hook = poly([_at(p, u, v, 0, 1.4), _at(p, u, v, 5, 2.5), _at(p, u, v, 6, 4.0), _at(p, u, v, 4.5, 1.5), _at(p, u, v, 0, -1.4)])
    part(icon, hook, "8e96a4", lambda x, y: "c8d0dc" if _local(p, u, v, x, y)[1] > 1 else "6a7080")
    col = run(11, 13, 3)
    runpart(icon, "e8bc4a", col, GOLDC)
    icon.put(29, 1, H("ffffff"))
    return icon


@item("club")
def club():
    # A knotty oak cudgel thickening to a heavy end studded with iron
    # nails, a leather-wrapped handle.
    icon = Icon()

    def width(y):
        return 2 if y > 20 else min(6, 2 + (21 - y) // 3)
    pieces = run(3, 29, width)
    pieces.update({(x, y): (0, 6) for (x, y) in ell(24.5, 6.5, 3.6, 3.6)})

    def tone(x, y):
        if (x, y) in pieces and pieces[(x, y)][1] == 6 and (x, y) in ell(24.5, 6.5, 3.6, 3.6):
            v = lit(x, y, 24.5, 6.5, 3.6, 3.6)
            return "c08a58" if v > 0.4 else "9a6a40" if v > -0.3 else "6a4428"
        o, w = pieces[(x, y)]
        return "c08a58" if o == 0 else "6a4428" if o == w - 1 else "9a6a40"
    part(icon, set(pieces), "8a5a34", tone)
    for (x, y) in ((21, 8), (17, 13), (20, 12)):
        paint(icon, [(x, y), (x + 1, y)], "5a3a22")
    for (x, y) in ((23, 4), (27, 7), (22, 9), (25, 10), (18, 11), (20, 14)):
        if (x, y) in icon.colour:
            icon.colour[(x, y)] = H("e4e8f0")
            if (x + 1, y + 1) in icon.colour:
                icon.colour[(x + 1, y + 1)] = H("6a7080")
    _grip(icon, 23, 29)
    return icon


# ----------------------------------------------------------------- staves

def _orb(icon, base, cx, cy, r, cols):
    return blob(icon, base, cx, cy, r, cols)


@item("staff")
def staff():
    # An apprentice's staff: a straight wooden staff whose head splits into
    # three tines holding a pale blue crystal orb.
    icon = Icon()
    _haft(icon, 12, 30)
    tines = {}
    for (x, y) in line((18, 13), (19, 7)) + line((19, 13), (25, 12)) + line((19, 12), (22, 9)):
        tines[(x, y)] = "b8864e" if x + y < 30 else "8e6036"
    part(icon, set(tines), "9a6a40", tines)
    _orb(icon, "8ae0e8", 22.5, 8.5, 3.4, ("ffffff", "c8f4f8", "6ad0e0", "3a8eaa"))
    icon.put(21, 7, H("ffffff"))
    return icon


@item("altar_staff")
def altar_staff():
    # A priest's staff from the Altar of Magic: pale wood, a gold cage of
    # four ribs round a white-violet orb, a gold ring below.
    icon = Icon()
    _haft(icon, 13, 30, PALEWOODC, "c8b282")
    _orb(icon, "e0d0ff", 22, 9, 4.0, ("ffffff", "f4ecff", "c8b0f0", "9078c8"))
    cage = set()
    for a in (-2.4, -0.8, 0.8, 2.4):
        for t in range(-4, 5):
            x = 22 + round(math.sin(a) * 4.3 * math.cos(t / 5.5))
            y = 9 + t
            if abs(x - 22) >= 1:
                cage.add((x, y))
    cage |= {(x, 13) for x in range(19, 26)} | {(21, 4), (22, 4), (23, 4)}
    part(icon, cage, "e8bc4a", lambda x, y: "fff0b0" if x < 22 and y < 9 else "e0a838" if x <= 23 else "a86a20")
    ring = run(14, 15, 3)
    runpart(icon, "e8bc4a", ring, GOLDC)
    _sparkle(icon, 27, 4)
    return icon


@item("ember_staff")
def ember_staff():
    # A charred black staff whose head is a split ember: a glowing orange
    # coal held in blackened prongs, flames rising from it.
    icon = Icon()
    _haft(icon, 12, 30, ("4a3a32", "5e4a40", "2e2420", "1e1614"), "3a2a22", grain=False)
    for y in (16, 21, 26):
        paint(icon, [(31 - y - 1, y)], "ff8a3a")
    prongs = {}
    for (x, y) in line((18, 13), (17, 8)) + line((19, 14), (24, 13)):
        prongs[(x, y)] = "5e4a40" if x + y < 31 else "2e2420"
    part(icon, set(prongs), "3a2a22", prongs)
    _orb(icon, "f08a3a", 21, 10, 3.2, ("fff6c0", "ffd060", "f07a2a", "b83a1a"))
    flame = {(22, 5): "ffe070", (23, 4): "ffb84a", (21, 6): "ffd060", (24, 6): "ff8a3a", (23, 3): "ff8a3a",
             (20, 6): "ffb84a", (25, 5): "ffe070", (22, 4): "fff6c0"}
    for p, c in flame.items():
        if p not in icon.colour:
            icon.put(*p, H(c), part=False)
            icon.no_outline.add(p)
    return icon


@item("wispkeeper")
def wispkeeper():
    # A grey-green staff with a silver crescent on top cradling a mint-green
    # wisp, two small wisps circling it.
    icon = Icon()
    _haft(icon, 12, 30, ("8aa898", "a8c4b4", "5e7a6c", "3e5448"), "6a8a7a")
    moon = {(x, y) for y in range(32) for x in range(32)
            if 3.0 <= math.hypot(x - 21.5, y - 9.5) <= 5.2 and x + y >= 27}
    part(icon, moon, "e0e6ee", lambda x, y: "ffffff" if x + y < 31 else "c8d0dc" if x + y < 36 else "8a94a8")
    _orb(icon, "8affd0", 21, 9, 2.2, ("ffffff", "d0fff0", "8affd0", "40c090"))
    for (x, y, c) in ((26, 3, "c8ffe8"), (27, 4, "8affd0"), (14, 6, "c8ffe8"), (15, 5, "8affd0"), (28, 13, "c8ffe8")):
        icon.put(x, y, H(c), part=False)
        icon.no_outline.add((x, y))
    return icon


# ----------------------------------------------------------------- bows

def _limb(icon, base, cols, span, depth, thick):
    """A bow stave curving out to the upper left between its tips at
    k = -span and +span along the diagonal (k = x - y). Lit on its outer
    (upper-left) side, shaded on its inner side."""
    pix = {}
    for y in range(32):
        for x in range(32):
            k, d = x - y, x + y - 31
            if abs(k) > span:
                continue
            t = k / span
            centre = -depth * (1 - t * t)
            th = thick * (1 - 0.45 * abs(t))
            off = d - centre
            if abs(off) <= th:
                pix[(x, y)] = cols[0] if off < -th * 0.3 else cols[2] if off < th * 0.5 else cols[3]
    part(icon, set(pix), base, pix)
    return pix


def _string(icon, span, off, colour):
    for k in range(-span, span + 1):
        d = off
        if (k + d + 31) % 2:
            d += 1
        x, y = (k + d + 31) // 2, (d + 31 - k) // 2
        if (x, y) not in icon.colour:
            icon.put(x, y, H(colour), part=False)
            icon.no_outline.add((x, y))


@item("bow")
def bow():
    # A hunter's longbow held upright on the diagonal: a curved yew stave,
    # a thin waxed string, a leather grip, horn nocks at the tips.
    icon = Icon()
    _string(icon, 21, 4, "c8b890")
    _limb(icon, "9a6a40", WOODC, 22, 8, 2.0)
    grip = {(x, y) for y in range(32) for x in range(32) if abs(x - y) <= 2 and -10.5 <= x + y - 31 <= -6}
    part(icon, grip, "8e5e3a", lambda x, y: "c8925a" if x + y - 31 < -9 else "8a5a32" if (x - y) % 2 else "5e3a20")
    for k in (-22, 22):
        nock = {(x, y) for y in range(32) for x in range(32) if abs(x - y - k) <= 1 and abs(x + y - 31 - 1) <= 1}
        part(icon, nock, "ece0c4", lambda x, y: "fffaf0" if x + y < 32 else "c8b48a")
    return icon


@item("heartstring")
def heartstring():
    # A recurve of dark red wood with gold-capped tips that curl back, a
    # thin pink string, a heart-shaped grip plate.
    icon = Icon()
    _string(icon, 20, 3, "f08a98")
    _limb(icon, "a83040", ("e0606a", "ffa0a8", "a83040", "6a1a28"), 21, 8, 2.2)
    for k in (-22, 22):
        cap = {(x, y) for y in range(32) for x in range(32) if abs(x - y - k) <= 1.2 and -1 <= x + y - 31 <= 3}
        part(icon, cap, "e8bc4a", lambda x, y: "fff0b0" if x + y < 32 else "e0a838" if x + y < 34 else "a86a20")
    heart = {(x, y) for y in range(32) for x in range(32)
             if (math.hypot(x - 10.5, y - 11) <= 1.6 or math.hypot(x - 12.5, y - 9) <= 1.6 or (x - y) in (-1, 0, 1) and 9 <= x <= 13 and x + y <= 21)}
    part(icon, heart, "d83a4c", lambda x, y: "ff9aa8" if x + y < 20 else "d83a4c" if x + y < 23 else "8a1830")
    return icon


@item("splitshot")
def splitshot():
    # A dark horn-backed recurve with two arrows nocked side by side, for
    # loosing both at once: steel-tipped stave, steel arrowheads, pale
    # fletching.
    icon = Icon()
    _string(icon, 20, 4, "c8b890")
    for kc in (-4, 4):
        for d in range(-11, 8):
            if (kc + d + 31) % 2 == 0:
                x, y = (kc + d + 31) // 2, (d + 31 - kc) // 2
                part(icon, {(x, y), (x + 1, y)} if d % 2 == 0 else {(x, y)}, "d8c8a0", "e6d6aa" if d < 0 else "c8b282")
    _limb(icon, "5e3e26", DARKWOODC, 22, 8, 2.0)
    for k in (-22, 22):
        tip = {(x, y) for y in range(32) for x in range(32) if abs(x - y - k) <= 1 and abs(x + y - 31 - 1) <= 1}
        part(icon, tip, "c4ccd8", lambda x, y: "f4f8ff" if x + y < 32 else "93a0b4")
    for kc in (-4, 4):
        head = {(x, y) for y in range(32) for x in range(32) if -17 <= x + y - 31 <= -11 and abs(x - y - kc) <= min(x + y - 31 + 17, 4) * 0.6}
        part(icon, head, "c4ccd8", lambda x, y: "e4e8f0" if x - y < kc else "7a8292")
        fl = {(x, y) for y in range(32) for x in range(32) if 3 <= x + y - 31 <= 7 and 0 < abs(x - y - kc) <= 1.5}
        part(icon, fl, "ece0c4", lambda x, y: "fffaf0" if x - y < kc else "d8c8a0")
    return icon


def _rod(lit_wood, dark_wood, edge, rings, grip, grip_edge, wrap, reel_cols, float_cols=("b8404a", "ffffff", "f07070"), gem=None):
    """A bent rod with a reel near the grip and a line hanging from the
    tip to a float. reel_cols = (lit, mid, shade, edge)."""
    icon = Icon()
    rod = {}
    for y in range(4, 30):
        bend = round(3 * ((29 - y) / 25.0) ** 2)
        x = 31 - y - bend
        rod[(x, y)] = lit_wood
        if y > 14:
            rod[(x + 1, y)] = dark_wood
    part(icon, set(rod), edge, rod)
    for y in (10, 16, 22):
        paint(icon, [p for p in rod if p[1] == y], rings)
    _grip(icon, 24, 29, grip, grip_edge, wrap=wrap)
    reel = ell(8.5, 20.5, 2.0, 2.0)
    part(icon, reel, reel_cols[3], lambda x, y: reel_cols[0] if lit(x, y, 8.5, 20.5, 2, 2) > 0.2 else reel_cols[1] if lit(x, y, 8.5, 20.5, 2, 2) > -0.4 else reel_cols[2])
    tip = min(rod, key=lambda p: p[1])
    for yy in range(tip[1] + 1, tip[1] + 15):
        icon.put(tip[0] + 1, yy, H("e8e4d8"), part=False)
        icon.no_outline.add((tip[0] + 1, yy))
    fx, fy = tip[0] + 1, tip[1] + 17
    flo = ell(fx, fy, 2.1, 2.4)
    part(icon, flo, float_cols[0], lambda x, y: float_cols[1] if y > fy else float_cols[2] if x < fx else float_cols[0])
    if gem:
        icon.sparkle(*gem)
    return icon


@item("fishing_rod")
def fishing_rod():
    # A bent cane rod with a reel near the grip, a line hanging from the
    # tip to a red and white float.
    return _rod("f0e2b8", "c8b282", "d8c8a0", "9a7a50", ("5e3a20", "8a5a32", "4a2e1a", "3a2416"), "5a3a26", "b07a4a",
                ("dce2ea", "8e96a4", "7a8292", "525a6a"))


@item("anglers_rod")
def anglers_rod():
    # A finer rod of dark lacquered wood with brass rings, a brass reel and
    # a green float.
    return _rod("b07a48", "7a4e2a", "6a4024", "e0b050", ("2e3a4a", "4a5a6e", "222a36", "161c26"), "1e2630", "c89a48",
                ("ffe08a", "d0a040", "a07828", "6a4a18"), ("2e7a48", "f4f0e0", "5ab070"))


@item("moonlit_rod")
def moonlit_rod():
    # A silver rod with pale blue bands, a silver reel and a moon-white
    # float; a glint at the tip.
    return _rod("eef2fa", "a8b4cc", "8a96b0", "7a9ae0", ("3a3a6a", "5a5a9a", "2a2a50", "1c1c38"), "22224a", "b8c8f0",
                ("ffffff", "c8d0e0", "9aa4b8", "5a6478"), ("5a6aa8", "ffffff", "c8d4ff"), gem=(4, 3))
