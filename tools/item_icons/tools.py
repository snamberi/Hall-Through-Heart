"""Gathering tools: a hatchet and a pickaxe for each metal, each its own
drawing. They lie on the same diagonal as weapons (see weapons.py)."""
import math

from icon_kit import Icon, ramp, hex_rgb, grip, across, at, near
from item_icons import item
from palette import BRONZE, IRON, DARK_IRON, MITHRIL, ADAMANT, WOOD, DARK_WOOD, PALE_WOOD, LEATHER, DARK_LEATHER, GOLD, WHITE


def _set(icon, k, d, colour):
    p = at(k, d) or at(k, d + 1)
    if p and p in icon.colour:
        icon.colour[p] = colour if isinstance(colour, tuple) else hex_rgb(colour)


def _haft(icon, k0, k1, wood):
    t = ramp(wood)
    p = icon.km(lambda k, d: k0 <= k <= k1 and abs(d) <= 1, t)
    across(icon, p, t)
    return p


def _head_light(icon, pixels, tones):
    # Light from the upper left: the cutting edge bright, the cheek mid,
    # the back toward the haft dark.
    for (x, y) in pixels:
        d = x + y - 31
        if (x + 1, y + 1) not in pixels and d < -3:
            icon.colour[(x, y)] = tones[0]
        elif (x - 1, y) not in pixels or (x, y - 1) not in pixels:
            icon.colour[(x, y)] = tones[1]
        elif (x + 1, y) not in pixels or (x, y + 1) not in pixels:
            icon.colour[(x, y)] = tones[4]
        elif d > -4:
            icon.colour[(x, y)] = tones[3]
        else:
            icon.colour[(x, y)] = tones[2]


@item("garden_hoe")
def garden_hoe():
    # A garden hoe: a long ash haft, an iron neck running out from the top
    # at a right angle, and a flat blade turned down toward the ground,
    # its ground edge bright.
    icon = Icon()
    _haft(icon, -24, 17, "9d693e")
    di = ramp(DARK_IRON)
    icon.km(lambda k, d: 15 <= k <= 19 and abs(d) <= 1.4, di)
    icon.km(lambda k, d: 16 <= k <= 19 and -10 <= d <= -1, di)
    t = ramp(IRON)
    p = icon.km(lambda k, d: 6 <= k <= 19 and -13 <= d <= -10 - max(0, 10 - k) * 0.5, t)
    _head_light(icon, p, t)
    lo = min(x - y for (x, y) in p)
    for (x, y) in p:
        if x - y <= lo + 1:
            icon.colour[(x, y)] = hex_rgb("e4e8f0")
    return icon


# ----------------------------------------------------------------- hatchets

def _wedge(k, d, kc, reach, edge_half, neck, drop):
    """An axe bit on the upper-left side of the haft: `neck` wide at the
    haft, `edge_half` either way along a curved edge `reach` out, its
    lower corner hanging `drop` down toward the grip (the beard)."""
    s = -d
    if s < 1:
        return False
    t = min(s / reach, 1.0)
    centre = kc - drop * t
    half = neck + (edge_half - neck) * t ** 1.5
    bulge = 1.4 * max(0.0, 1 - ((k - centre) / max(half, 1)) ** 2)
    return s <= reach + bulge and abs(k - centre) <= half


def _bit_light(icon, pixels, tones, edge=None):
    for (x, y) in pixels:
        s = -(x + y - 31)
        if (x + 1, y + 1) in pixels and (x - 1, y - 1) not in pixels:
            icon.colour[(x, y)] = (hex_rgb(edge) if isinstance(edge, str) else edge) if edge else tones[0]
        elif (x - 2, y - 2) not in pixels:
            icon.colour[(x, y)] = tones[1]
        elif s < 4:
            icon.colour[(x, y)] = tones[3]
        elif (x + 1, y) not in pixels or (x, y + 1) not in pixels:
            icon.colour[(x, y)] = tones[4]
        else:
            icon.colour[(x, y)] = tones[2]

@item("worn_hatchet")
def worn_hatchet():
    # A found hatchet: a small rust-pitted wedge with a chipped edge on a
    # split grey haft bound with twine where it cracked.
    icon = Icon()
    _haft(icon, -23, 18, "8a7a62")
    t = ramp("8a8a92")
    p = icon.km(lambda k, d: _wedge(k, d, 14, 11, 6.5, 2.5, 1.5), t)
    _bit_light(icon, p, t, "a8a8b0")
    for (k, d) in ((12, -4), (15, -6), (13, -7), (16, -3), (11, -2)):
        _set(icon, k, d, "8a5a3a")
    for (k, d) in ((18, -12), (19, -11)):
        p0 = at(k, d) or at(k, d + 1)
        if p0 in icon.colour:
            del icon.colour[p0]
    for k in (-4, -3):
        icon.km(lambda kk, d, k=k: kk == k and abs(d) <= 1, ramp("c8b088"))
    grip(icon, ramp("6a5a4a"), -23, -15, 1)
    return icon


@item("bronze_hatchet")
def bronze_hatchet():
    # A cast bronze head with a flared fan edge and a raised ridge round
    # its socket, wedged on an oak haft.
    icon = Icon()
    _haft(icon, -23, 18, WOOD)
    t = ramp(BRONZE)
    p = icon.km(lambda k, d: _wedge(k, d, 14, 12, 8.5, 2.4, 0), t)
    _bit_light(icon, p, t, "f0c890")
    icon.km(lambda k, d: 11 <= k <= 17 and abs(d) <= 1.5, ramp("a87038"))
    for k in (12, 16):
        _set(icon, k, -2, t[0])
    grip(icon, ramp(LEATHER), -23, -15, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


@item("iron_hatchet")
def iron_hatchet():
    # A forged iron hatchet: a bearded head, a poll hammered flat on the
    # back for driving wedges, a long leather grip.
    icon = Icon()
    _haft(icon, -23, 18, WOOD)
    t = ramp(IRON)
    p = icon.km(lambda k, d: _wedge(k, d, 15, 13, 8, 2.8, 3.5), t)
    _bit_light(icon, p, t, "e4e8f0")
    icon.km(lambda k, d: 12 <= k <= 16 and 1 <= d <= 3, ramp(DARK_IRON))
    grip(icon, ramp(LEATHER), -23, -14, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


@item("mithril_hatchet")
def mithril_hatchet():
    # A light pale-cyan head, thin and sweeping like a crescent moon, a
    # pale ash haft, a bright gleam on the edge.
    icon = Icon()
    _haft(icon, -23, 19, PALE_WOOD)
    t = ramp(MITHRIL)
    p = icon.km(lambda k, d: _wedge(k, d, 15, 13, 9, 2.2, 2.5) and not (math.hypot(k - 13, d + 2) < 5 and d < -3), t)
    _bit_light(icon, p, t, WHITE)
    icon.km(lambda k, d: 12 <= k <= 16 and abs(d) <= 1.5, ramp("4a8a9a"))
    icon.sparkle(*near(17, -13))
    grip(icon, ramp("3a5a6a"), -23, -15, 1, wrap=ramp("8ac8d8")[2])
    return icon


@item("adamantite_hatchet")
def adamantite_hatchet():
    # Heavy red-black adamantite: a thick angular head with a glowing seam
    # along the edge, a back spike, a dark haft.
    icon = Icon()
    _haft(icon, -23, 18, DARK_WOOD)
    t = ramp(ADAMANT)
    pts = icon.km(lambda k, d: _wedge(k, d, 14, 13, 9, 3.4, 2), t)
    _bit_light(icon, pts, t, "ffc8a0")
    for k in range(7, 22):
        _set(icon, k, -12 if k % 2 == 0 else -11, "ffc8a0")
    icon.km(lambda k, d: 13 <= k <= 15 and 1 <= d <= 6 - abs(k - 14) * 2, t)
    icon.km(lambda k, d: 11 <= k <= 17 and abs(d) <= 1.4, ramp("3a2228"))
    grip(icon, ramp("2a1a1a"), -23, -15, 1, wrap=ramp(ADAMANT)[3])
    return icon


# ----------------------------------------------------------------- pickaxes

def _pick(k, d, kc, span, bend, thick):
    if abs(d) > span:
        return False
    b = (d / span) ** 2 * bend
    th = thick * (1 - (abs(d) / span) ** 2 * 0.7)
    return abs(k - (kc - b)) <= th


@item("worn_pickaxe")
def worn_pickaxe():
    # A worn pick: one point snapped short, rust in the iron, a cracked
    # haft mended with twine.
    icon = Icon()
    _haft(icon, -22, 17, "8a7a62")
    t = ramp("8a8a92")
    p = icon.km(lambda k, d: _pick(k, d, 16, 11 if d < 0 else 6, 6, 2.2), t)
    across(icon, p, t)
    for (k, d) in ((13, -6), (15, -2), (11, -9), (14, 3)):
        _set(icon, k, d, "8a5a3a")
    icon.km(lambda k, d: 14 <= k <= 18 and abs(d) <= 1.5, ramp(DARK_IRON))
    for k in (-2, -1):
        icon.km(lambda kk, d, k=k: kk == k and abs(d) <= 1, ramp("c8b088"))
    grip(icon, ramp("6a5a4a"), -22, -14, 1)
    return icon


@item("bronze_pickaxe")
def bronze_pickaxe():
    # A bronze pick, thick and blunt-tipped as cast metal is, on oak.
    icon = Icon()
    _haft(icon, -22, 17, WOOD)
    t = ramp(BRONZE)
    p = icon.km(lambda k, d: _pick(k, d, 16, 10, 5, 2.6), t)
    across(icon, p, t)
    icon.km(lambda k, d: 13 <= k <= 19 and abs(d) <= 2, ramp("a87038"))
    _set(icon, 16, 0, t[0])
    grip(icon, ramp(LEATHER), -22, -14, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


@item("iron_pickaxe")
def iron_pickaxe():
    # The miner's iron pick: long curved points, sharp at both ends, an iron
    # wedge through the eye, a leather grip.
    icon = Icon()
    _haft(icon, -22, 17, WOOD)
    t = ramp(IRON)
    p = icon.km(lambda k, d: _pick(k, d, 16, 12, 6.5, 2.2), t)
    across(icon, p, t)
    icon.km(lambda k, d: 14 <= k <= 18 and abs(d) <= 1.6, ramp(DARK_IRON))
    _set(icon, 16, 0, "c8ccd8")
    grip(icon, ramp(LEATHER), -22, -14, 1, wrap=ramp(DARK_LEATHER)[2])
    return icon


@item("mithril_pickaxe")
def mithril_pickaxe():
    # A pale mithril pick with long fine points that sweep far back, a
    # blue-wrapped grip, gleams at both tips.
    icon = Icon()
    _haft(icon, -22, 18, PALE_WOOD)
    t = ramp(MITHRIL)
    p = icon.km(lambda k, d: _pick(k, d, 17, 13, 8, 2.0), t)
    across(icon, p, t)
    icon.km(lambda k, d: 15 <= k <= 19 and abs(d) <= 1.5, ramp("4a8a9a"))
    icon.sparkle(*near(10, -12))
    grip(icon, ramp("3a5a6a"), -22, -14, 1, wrap=ramp("8ac8d8")[2])
    return icon


@item("adamantite_pickaxe")
def adamantite_pickaxe():
    # A brutal adamantite pick: a heavy square hammer face on one side, a
    # single long hooked point on the other, glowing seams, a black haft.
    icon = Icon()
    _haft(icon, -22, 17, DARK_WOOD)
    t = ramp(ADAMANT)
    p = icon.km(lambda k, d: (-13 <= d <= 0 and _pick(k, d, 16, 13, 7, 2.4)) or (0 <= d <= 7 and abs(k - 16) <= 2.6), t)
    across(icon, p, t)
    for d in range(-11, 0, 2):
        _set(icon, 16 - round((d / 13) ** 2 * 7), d, "ffc8a0")
    icon.km(lambda k, d: 14 <= k <= 18 and abs(d) <= 1.4, ramp("3a2228"))
    grip(icon, ramp("2a1a1a"), -22, -14, 1, wrap=ramp(ADAMANT)[3])
    return icon
