"""Gathering tools: a hoe, and a hatchet and a pickaxe for each metal, each
its own drawing with hand-placed light (hand.py). They lie on the same
diagonal as the weapons (see weapons.py)."""
from icon_kit import Icon
from item_icons import item
from hand import (H, part, paint, poly, run, runpart, axis_at, _grip, _haft, _uv, _at, _local, _axe_head,
                  IRON, BRONZEC, MITHRILC, ADAMC, WOODC, DARKWOODC, PALEWOODC, LEATHERC)

WORN = ("a8a8b0", "d4d4dc", "7a7a84", "4e4e58")
GREYWOOD = ("a8987c", "c4b498", "7a6c56", "54483a")


def _pick(icon, base, cols, y, span, bend, thick, left=1.0, right=1.0, tip_c=None):
    """A pick head across the haft at row y: a bar `span` pixels each way
    (left/right scale each arm), curving down toward the grip by `bend`,
    `thick` at the eye and tapering to points. Its upper face is lit, its
    underside in shade, the points bright."""
    p, u, v = _uv(*axis_at(y))
    pix = {}
    for yy in range(32):
        for xx in range(32):
            s, t = _local(p, u, v, xx, yy)
            reach = span * (left if s > 0 else right)
            if abs(s) > reach:
                continue
            f = abs(s) / reach
            centre = -bend * f * f
            th = thick * (1 - 0.75 * f ** 1.5)
            off = t - centre
            if abs(off) <= th:
                if f > 0.82:
                    c = tip_c or cols[1]
                elif off > th * 0.25:
                    c = cols[0]
                elif off > -th * 0.45:
                    c = cols[2]
                else:
                    c = cols[3]
                pix[(xx, yy)] = c
    part(icon, set(pix), base, pix)
    return pix


def _eye(icon, y, cols=("8e96a4", "c8d0dc", "5a6070", "3e4250"), base="5a5e6c"):
    """The socket where the head is wedged on: a short collar of metal."""
    ring = run(y - 1, y + 1, 3)
    runpart(icon, base, ring, cols)


# ------------------------------------------------------------------- hoe

@item("garden_hoe")
def garden_hoe():
    # A garden hoe: a long ash haft, an iron neck running out from the top
    # at a right angle, and a flat blade turned down toward the ground, its
    # ground edge bright.
    icon = Icon()
    _haft(icon, 5, 30)
    p, u, v = _uv(*axis_at(6))
    neck = poly([_at(p, u, v, 0, 1.2), _at(p, u, v, 8, 1.2), _at(p, u, v, 8, -0.6), _at(p, u, v, 0, -1.2)])
    part(icon, neck, "5a5e6c", lambda x, y: "8e96a4" if _local(p, u, v, x, y)[1] > 0.3 else "4a4e5c")
    blade = poly([_at(p, u, v, 7.0, 0.8), _at(p, u, v, 10.6, 0.8), _at(p, u, v, 10.6, -8.0), _at(p, u, v, 7.0, -6.5)])

    def tone(x, y):
        s, t = _local(p, u, v, x, y)
        if t < -6.3:
            return "f4f8ff"
        return "c8d2e0" if s < 8.6 else "93a0b4" if s < 9.8 else "65708a"
    part(icon, blade, "8e96a4", tone)
    return icon


# ----------------------------------------------------------------- hatchets

@item("worn_hatchet")
def worn_hatchet():
    # A found hatchet: a small rust-pitted wedge with a chipped edge on a
    # split grey haft bound with twine where it cracked.
    icon = Icon()
    _haft(icon, 5, 30, GREYWOOD, "8a7a62")
    head = _axe_head(icon, "8a8a92", WORN, 8, 8, 4.5, 2.2, beard=1.5, side=-1, edge_c="c8c8d0")
    paint(icon, [(x, y) for (x, y) in head if (x * 7 + y * 3) % 13 == 0], "9a5a36")
    for p in ((25, 13), (26, 13)):
        icon.colour.pop(p, None)
        icon.part.pop(p, None)
    twine = run(17, 19, 2)
    part(icon, set(twine), "c8b088", lambda x, y: "e0cca0" if twine[(x, y)][0] == 0 else "a8905e")
    _grip(icon, 25, 30, ("7a6a5a", "9a8a78", "5a4c40", "3e342a"), "6a5a4a")
    return icon


@item("bronze_hatchet")
def bronze_hatchet():
    # A cast bronze head with a flared fan edge and a raised ridge round its
    # socket, wedged on an oak haft.
    icon = Icon()
    _haft(icon, 5, 30)
    _axe_head(icon, "c8904a", BRONZEC, 8, 9, 6.0, 3.0, beard=1.5, side=-1, edge_c="f8d8a0")
    _eye(icon, 8, BRONZEC, "c8904a")
    _grip(icon, 24, 30)
    return icon


@item("iron_hatchet")
def iron_hatchet():
    # A forged iron hatchet: a bearded head, a poll hammered flat on the
    # back for driving wedges, a long leather grip.
    icon = Icon()
    _haft(icon, 5, 30)
    _axe_head(icon, "8e96a4", IRON, 8, 10, 5.5, 2.4, beard=3.0, side=-1, edge_c="eef2f8")
    p, u, v = _uv(*axis_at(8))
    poll = poly([_at(p, u, v, 0, 1.8), _at(p, u, v, 3.2, 1.8), _at(p, u, v, 3.2, -1.8), _at(p, u, v, 0, -1.8)])
    part(icon, poll, "5a5e6c", lambda x, y: "a8b0bc" if _local(p, u, v, x, y)[1] > 0.5 else "5a6070")
    _grip(icon, 22, 30)
    return icon


@item("mithril_hatchet")
def mithril_hatchet():
    # A light pale-cyan head, thin and sweeping like a crescent moon, a
    # pale ash haft, a bright gleam on the edge.
    icon = Icon()
    _haft(icon, 5, 30, PALEWOODC, "c8b282")
    head = _axe_head(icon, "8ae0e8", MITHRILC, 8, 10, 7.0, 2.0, beard=2.5, side=-1, edge_c="ffffff")
    p, u, v = _uv(*axis_at(8))
    _eye(icon, 8, ("68c0d0", "f0ffff", "3a8496", "2a6070"), "4a8a9a")
    _grip(icon, 24, 30, ("3a5a6a", "5a7a8a", "2a4250", "1c2c36"), "3a5a6a", wrap="8ac8d8")
    icon.sparkle(*[round(c) for c in _at(p, (u[0] * -1, u[1] * -1), v, 10.5, 4)])
    return icon


@item("adamantite_hatchet")
def adamantite_hatchet():
    # Heavy red-black adamantite: a thick angular head with a glowing seam
    # along the edge, a back spike, a dark haft.
    icon = Icon()
    _haft(icon, 5, 30, DARKWOODC, "5e3e26")
    head = _axe_head(icon, "d8605a", ADAMC, 8, 10, 6.5, 3.0, beard=2.0, side=-1, edge_c="ffc8a0")
    p, u, v = _uv(*axis_at(8))
    for (x, y) in head:
        s, t = _local(p, u, v, x, y)
        if -s > 8.0 and -s < 9.2:
            icon.colour[(x, y)] = H("ffe0a0")
    spike = poly([_at(p, u, v, 0, 1.6), _at(p, u, v, 5.5, 0), _at(p, u, v, 0, -1.6)])
    part(icon, spike, "d8605a", lambda x, y: "ec7a70" if _local(p, u, v, x, y)[1] > 0 else "7e2430")
    _eye(icon, 8, ("4a3a3a", "6a5050", "2e2222", "1e1414"), "3a2228")
    _grip(icon, 24, 30, ("3a2a2a", "5a4040", "2a1a1a", "1a1010"), "2a1a1a", wrap="c04a46")
    return icon


# ----------------------------------------------------------------- pickaxes

@item("worn_pickaxe")
def worn_pickaxe():
    # A worn pick: one point snapped short, rust in the iron, a cracked haft
    # mended with twine.
    icon = Icon()
    _haft(icon, 7, 30, GREYWOOD, "8a7a62")
    head = _pick(icon, "8a8a92", WORN, 7, 9.5, 3.0, 1.8, left=1.0, right=0.6)
    paint(icon, [(x, y) for (x, y) in head if (x * 5 + y * 7) % 8 == 0], "9a5a36")
    twine = run(18, 20, 2)
    part(icon, set(twine), "c8b088", lambda x, y: "e0cca0" if twine[(x, y)][0] == 0 else "a8905e")
    return icon


@item("bronze_pickaxe")
def bronze_pickaxe():
    # A bronze pick, thick and blunt-tipped as cast metal is, on oak.
    icon = Icon()
    _haft(icon, 7, 30)
    _pick(icon, "c8904a", BRONZEC, 7, 9.5, 2.6, 2.3, tip_c="e0a868")
    _eye(icon, 7, BRONZEC, "c8904a")
    return icon


@item("iron_pickaxe")
def iron_pickaxe():
    # The miner's iron pick: long curved points, sharp at both ends, an iron
    # wedge through the eye, a leather grip.
    icon = Icon()
    _haft(icon, 7, 30)
    _pick(icon, "8e96a4", IRON, 7, 11, 3.6, 1.9, tip_c="eef2f8")
    _eye(icon, 7)
    _grip(icon, 24, 30)
    return icon


@item("mithril_pickaxe")
def mithril_pickaxe():
    # A pale mithril pick with long fine points that sweep far back, a
    # blue-wrapped grip, gleams at both tips.
    icon = Icon()
    _haft(icon, 7, 30, PALEWOODC, "c8b282")
    _pick(icon, "8ae0e8", MITHRILC, 7, 12, 4.6, 1.6, tip_c="ffffff")
    _eye(icon, 7, ("68c0d0", "f0ffff", "3a8496", "2a6070"), "4a8a9a")
    _grip(icon, 24, 30, ("3a5a6a", "5a7a8a", "2a4250", "1c2c36"), "3a5a6a", wrap="8ac8d8")
    return icon


@item("adamantite_pickaxe")
def adamantite_pickaxe():
    # A brutal adamantite pick: a heavy square hammer face on one side, a
    # single long hooked point on the other, glowing seams, a black haft.
    icon = Icon()
    _haft(icon, 7, 30, DARKWOODC, "5e3e26")
    head = _pick(icon, "d8605a", ADAMC, 7, 11, 3.8, 2.2, left=1.0, right=0.45, tip_c="ffc0b0")
    p, u, v = _uv(*axis_at(7))
    hammer = poly([_at(p, u, v, -2, 2.8), _at(p, u, v, -6, 2.8), _at(p, u, v, -6, -2.6), _at(p, u, v, -2, -2.6)])
    part(icon, hammer, "d8605a", lambda x, y: "ec7a70" if _local(p, u, v, x, y)[1] > 1 else "c04a46" if _local(p, u, v, x, y)[1] > -1.5 else "7e2430")
    paint(icon, [q for q in head if abs(_local(p, u, v, *q)[1] + 3.8 * (_local(p, u, v, *q)[0] / 11) ** 2) < 0.4 and _local(p, u, v, *q)[0] > 2], "ffe0a0")
    _eye(icon, 7, ("4a3a3a", "6a5050", "2e2222", "1e1414"), "3a2228")
    _grip(icon, 24, 30, ("3a2a2a", "5a4040", "2a1a1a", "1a1010"), "2a1a1a", wrap="c04a46")
    return icon
