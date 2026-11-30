#!/usr/bin/env python3
"""The peoples' buildings, drawn pixel by pixel at the size they stand in
the world (128x128 frames, shown at scale 1, never stretched), each seen as
it stands: its front square on, its east side going back up the screen (two
pixels across for each one up), its roof from above, light from the left.

Three ways of building, fifteen houses each:
  human  timber frames over plaster on a stone footing, tiled, slated or
         thatched gables, chimneys, dormers, shutters, porches, flower boxes
  elf    pale birch and living branches curving up into the roof, curved
         roofs of leaf shingles, arched windows with a soft glow, vines,
         lanterns; domes, spires, tiers and houses up on their own roots
  dwarf  heavy blocks of dressed stone, iron-banded round-topped doors, deep
         warm windows, low slate or turf roofs, forge chimneys with embers,
         carved runes; some dug into the hillside
and the goblins' camp: four patchwork tents and the leader's great tent, and
a castle for the villages that have a king.

Writes assets/sprites/houses.png (one row per people: 15 houses; a fourth row
of tents) and assets/sprites/castle.png (one 256x224 frame).

Run from the repository root:  python3 tools/generate_houses.py
"""
import math
import os
import random
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from generate_flora import Canvas, C, ramp  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sprites")
W = H = 128
GROUND = 124


# Where smoke leaves each chimney, by (people, variant), in frame pixels.
CHIMNEYS = {}


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (c[3],)


# ------------------------------------------------------------------ parts
def footing(c, x0, x1, y0, y1, stone):
    c.shade("rect", (x0, y0, x1, y1), stone, dither=False)
    for y in range(y0 + 2, y1, 3):
        off = 0 if (y // 3) % 2 else 3
        for x in range(x0 + off, x1, 6):
            c.put(x, y, shade(stone[2], 0.8))
    c.fill("rect", (x0, y0, x1, y0), stone[0])


def plaster_wall(c, x0, x1, y0, y1, plaster, beam):
    c.shade("rect", (x0, y0, x1, y1), plaster, dither=False)
    # Timber frame: posts, a rail and braces.
    for x in (x0, x1 - 2, (x0 + x1) // 2 - 1):
        c.fill("rect", (x, y0, x + 2, y1), beam)
    c.fill("rect", (x0, y0, x1, y0 + 1), beam)
    c.fill("rect", (x0, y1 - 1, x1, y1), beam)
    mid = (y0 + y1) // 2
    c.fill("line", (x0 + 2, y1 - 2, (x0 + x1) // 2 - 2, mid), beam, 2)
    c.fill("line", (x1 - 3, y1 - 2, (x0 + x1) // 2 + 2, mid), beam, 2)


def stone_wall(c, x0, x1, y0, y1, stone):
    c.shade("rect", (x0, y0, x1, y1), stone, dither=False)
    r = random.Random(x0 * 7 + y0)
    y = y0
    row = 0
    while y < y1:
        h = 4 if row % 2 else 5
        x = x0 - (r.randrange(0, 4) if row % 2 else 0)
        while x < x1:
            w = r.randrange(6, 11)
            c.fill("rect", (max(x, x0), y, min(x + w, x1), y), shade(stone[0], 1.05))
            c.fill("rect", (min(x + w, x1), y, min(x + w, x1), min(y + h - 1, y1)), shade(stone[2], 0.72))
            x += w + 1
        c.fill("rect", (x0, y + h - 1, x1, y + h - 1), shade(stone[2], 0.72))
        y += h
        row += 1


def plank_wall(c, x0, x1, y0, y1, wood):
    c.shade("rect", (x0, y0, x1, y1), wood, dither=False)
    for x in range(x0 + 3, x1, 4):
        c.fill("rect", (x, y0, x, y1), shade(wood[2], 0.85))


def window(c, x, y, w=8, h=9, frame=None, glow=C("f0c870"), arched=False, shutters=None, box=None):
    frame = frame or C("3a2a1e")
    if arched:
        c.fill("ellipse", (x - 1, y - 2, x + w + 1, y + 4), frame)
    c.fill("rect", (x - 1, y + (1 if arched else 0), x + w + 1, y + h + 1), frame)
    if arched:
        c.fill("ellipse", (x, y - 1, x + w, y + 5), glow)
    c.fill("rect", (x, y + 2, x + w, y + h), glow)
    c.fill("rect", (x + w // 2, y, x + w // 2, y + h), frame)
    c.fill("rect", (x, y + h // 2 + 1, x + w, y + h // 2 + 1), frame)
    c.put(x + 1, y + 3, shade(glow, 1.25))
    if shutters:
        c.shade("rect", (x - 4, y, x - 2, y + h + 1), shutters, dither=False)
        c.shade("rect", (x + w + 2, y, x + w + 4, y + h + 1), shutters, dither=False)
    if box:
        c.shade("rect", (x - 2, y + h + 2, x + w + 2, y + h + 4), ramp("8a5e3a", "6a4428", "4a2e1c"), dither=False)
        for k in range(x - 1, x + w + 2, 2):
            c.put(k, y + h + 1, box[k % len(box)])


def door(c, x, y1, w=10, h=16, wood=None, arched=True, iron=False, round_top=False):
    wood = wood or ramp("8a5a34", "6a4226", "48301a")
    top = y1 - h
    if arched or round_top:
        c.shade("ellipse", (x, top - 2, x + w, top + w // 2 + 2), wood, dither=False)
    c.shade("rect", (x, top + 2, x + w, y1), wood, dither=False)
    for k in range(x + 3, x + w, 3):
        c.fill("rect", (k, top + 1, k, y1), shade(wood[2], 0.85))
    if iron:
        for yy in (top + 4, y1 - 4):
            c.fill("rect", (x, yy, x + w, yy + 1), C("4a4e56"))
            c.put(x + 1, yy, C("9aa0aa"))
    c.put(x + w - 3, (top + y1) // 2 + 2, C("e8c060"))
    c.fill("rect", (x - 1, y1, x + w + 1, y1 + 1), C("6a6670"))


def gable_roof(c, x0, x1, base, peak, colours, kind="tile", overhang=4):
    """A roof seen from the front and a little above: a gable end in front
    and the roof's slope behind it, in rows of tiles, slates or thatch."""
    mid = (x0 + x1) // 2
    pts = [(x0 - overhang, base), (mid, peak), (x1 + overhang, base)]
    c.shade("poly", pts + [(x1 + overhang, base + 2), (x0 - overhang, base + 2)], colours, dither=False)
    r = random.Random(x0 + peak)
    for y in range(peak + 3, base + 2, 3 if kind != "thatch" else 2):
        span = (y - peak) / max(base - peak, 1)
        a = int(mid - (mid - x0 + overhang) * span)
        b = int(mid + (x1 + overhang - mid) * span)
        if kind == "thatch":
            for x in range(a + 1, b, 2):
                c.put(x, y, colours[0] if r.random() < 0.4 else colours[2])
        else:
            c.fill("rect", (a + 1, y, b - 1, y), shade(colours[2], 0.85))
            step = 5 if kind == "tile" else 4
            for x in range(a + 2 + (y // 3) % 2 * 2, b - 1, step):
                c.put(x, y - 1, shade(colours[2], 0.8))
    # The ridge and the bargeboards.
    c.fill("line", (x0 - overhang, base, mid, peak), shade(colours[2], 0.65), 1)
    c.fill("line", (mid, peak, x1 + overhang, base), shade(colours[2], 0.65), 1)
    c.fill("rect", (mid - 1, peak - 1, mid + 1, peak), shade(colours[0], 1.1))


def curved_roof(c, x0, x1, base, peak, colours, tip=True):
    """An elven roof: sweeping up to a point, its eaves curling out, laid in
    leaf-shaped shingles."""
    mid = (x0 + x1) // 2
    pts = []
    for k in range(21):
        t = k / 20
        x = x0 - 6 + (x1 - x0 + 12) * t
        lift = 1 - abs(t - 0.5) * 2
        y = base - (base - peak) * (lift ** 1.7) - (3 if t < 0.06 or t > 0.94 else 0)
        pts.append((x, y))
    pts += [(x1 + 6, base + 2), (x0 - 6, base + 2)]
    c.shade("poly", pts, colours, dither=False)
    scallops(c, x0 - 5, x1 + 6, peak + 4, base + 1, colours)
    if tip:
        c.fill("line", (mid, peak, mid, peak - 7), C("d8c890"), 1)
        c.put(mid, peak - 8, C("fff0b0"))


def scallops(c, x0, x1, y0, y1, colours):
    """Rows of rounded leaf shingles over whatever is already drawn there."""
    inside = set(c.filled)
    for row, y in enumerate(range(y0, y1, 4)):
        for x in range(x0 + (row % 2) * 2, x1, 4):
            for (dx, dy, tone) in ((0, 0, 2), (3, 0, 2), (1, 1, 2), (2, 1, 2), (1, -2, 0)):
                if (x + dx, y + dy) in inside:
                    c.put(x + dx, y + dy, shade(colours[2], 0.85) if tone == 2 else colours[0])


def flat_battlement(c, x0, x1, y, stone):
    c.shade("rect", (x0 - 2, y - 3, x1 + 2, y + 1), stone, dither=False)
    for x in range(x0 - 2, x1 + 1, 6):
        c.shade("rect", (x, y - 7, x + 3, y - 3), stone, dither=False)


def chimney(c, x, top, base, stone, smoke=True, ember=False):
    c.shade("rect", (x, top, x + 6, base), stone, dither=False)
    c.fill("rect", (x - 1, top - 1, x + 7, top + 1), shade(stone[2], 0.8))
    if ember:
        c.fill("rect", (x + 1, top + 2, x + 5, top + 3), C("ff8a30"))
        c.put(x + 3, top + 2, C("ffe080"))


def vines(c, x0, x1, y0, y1, seed):
    r = random.Random(seed)
    for _ in range(3):
        x = r.randrange(x0, x1)
        for y in range(y0, y0 + r.randrange((y1 - y0) // 2, y1 - y0)):
            x += r.choice((-1, 0, 0, 1))
            if x0 <= x <= x1:
                c.put(x, y, C("4e8a3a") if y % 3 else C("7ab050"))


def lantern(c, x, y, glow=C("ffd890")):
    c.fill("line", (x, y - 4, x, y), C("3a3430"))
    c.fill("rect", (x - 1, y, x + 1, y + 3), glow)
    c.put(x, y + 1, C("ffffff"))


# ------------------------------------------------------------------ humans
HUMAN_ROOFS = {
    "red": (ramp("d0705a", "a84e3c", "6e3024"), "tile"), "slate": (ramp("7a8496", "566074", "3a4252"), "slate"),
    "thatch": (ramp("d8b870", "b08c48", "7a5e2c"), "thatch"), "blue": (ramp("6a88b8", "4a6494", "30426a"), "tile"),
    "green": (ramp("7a9a5a", "56744a", "38502e"), "tile"), "brown": (ramp("a07a54", "7a5838", "4e3822"), "tile"),
}
HUMAN = [
    dict(w=56, storeys=1, roof="red", plaster="e8dcc4", chimney=True, box=True),
    dict(w=60, storeys=1, roof="thatch", plaster="e0d2b4", porch=True),
    dict(w=64, storeys=2, roof="slate", plaster="ece4d4", chimney=True, dormer=True),
    dict(w=52, storeys=1, roof="blue", plaster="dcd8c8", box=True, shutters="4a6494"),
    dict(w=72, storeys=2, roof="red", plaster="e4d4b8", chimney=True, sign="inn", porch=True),
    dict(w=58, storeys=1, roof="brown", plaster="d8c8a8", lean=True),
    dict(w=66, storeys=2, roof="green", plaster="e8e0cc", shutters="56744a", box=True),
    dict(w=54, storeys=1, roof="thatch", plaster="eadcc0", chimney=True, vines=True),
    dict(w=76, storeys=2, roof="slate", plaster="dcd4c4", sign="smith", chimney=True, ember=True),
    dict(w=60, storeys=1, roof="red", plaster="f0e6d2", tower=True),
    dict(w=62, storeys=2, roof="blue", plaster="e0d8c8", dormer=True, porch=True),
    dict(w=56, storeys=1, roof="brown", plaster="d4c4a4", shutters="8a4a3a", box=True, lean=True),
    dict(w=70, storeys=2, roof="thatch", plaster="e6d8bc", chimney=True, sign="bakery"),
    dict(w=50, storeys=1, roof="green", plaster="ece2d0", vines=True, box=True),
    dict(w=68, storeys=2, roof="red", plaster="e2d6be", tower=True, chimney=True),
]


# ------------------------------------------------------------------ depth
# Every building is drawn as it stands, seen from the front and a little
# above and to the right: its front face square on, its east side going
# back up the screen (two pixels across for each one up), and its roof from
# above. These help with the side faces and the roofs.

def back(dx):
    """How far up the screen a point `dx` along a side face has gone."""
    return (dx + 1) // 2


def side(c, x, d, v0, v1, paint):
    """A face going back up-right from column `x`, `d` columns deep. `paint`
    gives the colour of the point `dx` along it and `v` down it (counted as
    on the front face, before it recedes), or None to leave it."""
    for dx in range(d):
        for v in range(v0, v1 + 1):
            colour = paint(dx, v)
            if colour is not None:
                c.put(x + dx, v - back(dx), colour)


def side_window(dx, v, x, y, w, h, glow, frame, sill=None):
    """The colour of a window on a side face, if (dx, v) falls on it."""
    if not (x - 1 <= dx <= x + w and y - 1 <= v <= y + h + 1):
        return None
    if dx in (x - 1, x + w) or v in (y - 1, y + h + 1):
        return sill if (sill and v == y + h + 1) else frame
    if dx == x + w // 2 or v == y + h // 2:
        return frame
    # Seen at a slant: the far half of each pane darker.
    return glow if dx < x + w // 2 else shade(glow, 0.82)


def box_top(c, x0, x1, y, d, colours):
    """The flat top of a box seen from above: front edge x0..x1 at row y,
    `d` deep."""
    c.shade("poly", [(x0, y), (x0 + d, y - back(d)), (x1 + d, y - back(d)), (x1, y)], colours, dither=False)


def slope(c, front_a, front_b, d, colours, kind, seed, lit=True):
    """One slope of a roof whose ridge runs back up-right: the slope's front
    edge from `front_a` (at the ridge) to `front_b` (at the eave), swept `d`
    deep. Laid in rows of tiles, slates or thatch running with the ridge."""
    (ax, ay), (bx, by) = front_a, front_b
    dy = back(d)
    pts = [(ax, ay), (ax + d, ay - dy), (bx + d, by - dy), (bx, by)]
    base = colours[0] if lit else colours[1]
    dark = colours[1] if lit else colours[2]
    c.fill("poly", pts, base)
    r = random.Random(seed)
    length = max(abs(by - ay), abs(bx - ax))
    rows = 3 if kind != "thatch" else 2
    for k in range(rows, length + 1, rows):
        t = k / length
        px, py = round(ax + (bx - ax) * t), round(ay + (by - ay) * t)
        if kind == "thatch":
            for j in range(0, d, 2):
                if r.random() < 0.55:
                    c.put(px + j, py - back(j), dark if r.random() < 0.6 else colours[0])
                    c.put(px + j, py - back(j) + 1, dark)
        else:
            c.fill("line", (px, py, px + d, py - dy), shade(dark, 0.92), 1)
            step = 5 if kind == "tile" else 4
            for j in range((k // rows) % 2 * 2 + 1, d, step):
                c.put(px + j, py - back(j) - 1, shade(dark, 0.8))
    # Light along the lit edge of the eave, a dark line at the slope's foot.
    c.fill("line", (bx, by, bx + d, by - dy), shade(colours[2], 0.8), 1)
    return pts


def gable_house_roof(c, x0, x1, base, peak, d, colours, kind, seed, overhang=3):
    """A roof whose gable end faces you and whose ridge runs back: the west
    slope in the light, the east in shade, a ridge cap, and the bargeboards
    along the front gable."""
    mid = (x0 + x1) // 2
    left = (x0 - overhang, base + 1)
    right = (x1 + overhang, base + 1)
    slope(c, (mid, peak), left, d, colours, kind, seed, lit=True)
    slope(c, (mid, peak), right, d, colours, kind, seed + 1, lit=False)
    # The ridge cap.
    c.fill("line", (mid, peak - 1, mid + d, peak - 1 - back(d)), shade(colours[0], 1.12), 1)
    c.fill("line", (mid, peak, mid + d, peak - back(d)), shade(colours[2], 0.75), 1)


def gable_end(c, x0, x1, base, peak, plaster, beam, roof):
    """The front gable under the roof: plaster in a timber frame, and the
    bargeboards over its edges."""
    mid = (x0 + x1) // 2
    c.fill("poly", [(x0, base), (mid, peak + 3), (x1, base)], shade(plaster, 0.95))
    c.fill("rect", (x0, base - 1, x1, base), beam)
    c.fill("line", (mid, peak + 4, mid, base), beam, 2)
    c.fill("line", (mid - 1, base - 2, (x0 + mid) // 2 + 2, (base + peak) // 2 + 3), beam, 1)
    c.fill("line", (mid + 1, base - 2, (x1 + mid) // 2 - 2, (base + peak) // 2 + 3), beam, 1)
    for k, (a, b) in enumerate((((x0 - 4, base + 2), (mid, peak)), ((mid, peak), (x1 + 4, base + 2)))):
        c.fill("line", (a[0], a[1], b[0], b[1]), shade(roof[2], 0.6), 3)
        c.fill("line", (a[0], a[1] - 1, b[0], b[1] - 1), shade(roof[0], 1.05) if k == 0 else roof[1], 1)


def box_chimney(c, x, y_foot, height, stone, ember=False):
    """A chimney of two faces standing on a roof: its foot at row y_foot."""
    top = y_foot - height
    c.shade("rect", (x, top, x + 5, y_foot), stone, dither=False)
    side(c, x + 6, 3, top, y_foot, lambda dx, v: shade(stone[2], 0.85))
    for y in range(top + 3, y_foot, 4):
        c.fill("rect", (x, y, x + 5, y), shade(stone[2], 0.8))
    box_top(c, x - 1, x + 6, top, 3, [shade(stone[0], 1.05)] * 3)
    c.fill("rect", (x + 1, top - 1, x + 6, top - 1), C("2a2420"))
    if ember:
        c.put(x + 3, top - 1, C("ff8a30"))
        c.put(x + 4, top - 1, C("ffd060"))
    return (x + 4, top - 3)


def human_house(spec, seed):
    """A timber-framed house with its gable to you: plaster panels between
    dark beams over a stone footing, the east side going back with its own
    windows, and the roof's two slopes running back from the gable."""
    c = Canvas(W, H)
    w = spec["w"]
    d = max(18, round(w * 0.4))
    fw = w - d
    x0 = 64 - w // 2
    x1 = x0 + fw
    mid = (x0 + x1) // 2
    storey = 22
    wall_top = GROUND - 6 - storey * spec["storeys"]
    beam = C("4a3424")
    lit = C(spec["plaster"])
    plaster = [lit, shade(lit, 0.92), shade(lit, 0.8)]
    side_plaster = shade(lit, 0.76)
    stone = ramp("a8a2ac", "86808c", "5e5866")
    roof, kind = HUMAN_ROOFS[spec["roof"]]
    glow = C("f0c870")
    c.shadow(64 + 4, GROUND - back(d) // 2, w // 2 + 8, back(d) // 2 + 4)

    if spec.get("tower"):
        # A round stair tower at the west corner, its cone roof lit on the left.
        tx = x0 - 13
        tw = 15
        ttop = wall_top - 16
        c.shade("rect", (tx, ttop, tx + tw, GROUND - 1), stone, light=(-1.0, 0.0), dither=False)
        for y in range(ttop + 3, GROUND - 1, 5):
            c.fill("rect", (tx, y, tx + tw, y), shade(stone[2], 0.8))
        c.shade("ellipse", (tx - 1, GROUND - 4, tx + tw + 1, GROUND + 1), stone, dither=False)
        c.shade("poly", [(tx - 3, ttop + 1), (tx + tw // 2, ttop - 22), (tx + tw + 3, ttop + 1)], roof, light=(-1.0, -0.2), dither=False)
        c.shade("ellipse", (tx - 3, ttop - 1, tx + tw + 3, ttop + 3), roof, dither=False)
        c.fill("line", (tx + tw // 2, ttop - 22, tx + tw // 2, ttop - 27), C("5a4a3a"))
        window(c, tx + 5, ttop + 8, 5, 8, arched=True)

    if spec.get("lean"):
        # A woodshed against the east side, its roof sloping off it.
        lx = x1 + d - 2
        ly = GROUND - back(d - 2)
        plank_wall(c, lx, lx + 13, ly - 16, ly, ramp("9a7048", "7a5434", "56381e"))
        c.shade("poly", [(lx - 2, ly - 20), (lx + 16, ly - 13), (lx + 16, ly - 11), (lx - 2, ly - 17)], roof, dither=False)
        for k in range(3):
            c.shade("ellipse", (lx + 2 + k * 4, ly - 6, lx + 6 + k * 4, ly - 2), ramp("c8a070", "a07c50", "6e5434"), dither=False)

    # The east side: footing, plaster between posts and rails, its windows.
    windows = []
    if d >= 20:
        windows.append((d // 2 - 4, GROUND - 6 - 16))
        if spec["storeys"] == 2:
            windows.append((d // 2 - 4, GROUND - 6 - storey - 15))

    def east(dx, v):
        if v >= GROUND - 6:
            course = (v - (GROUND - 6)) % 3 == 2 or (dx + (v // 3) * 3) % 7 == 0
            return shade(stone[1], 0.78) if course else shade(stone[2], 0.95)
        for (wx, wy) in windows:
            colour = side_window(dx, v, wx, wy, 8, 9, glow, C("3a2a1e"), C("6a4428") if spec.get("box") else None)
            if colour is not None:
                return colour
        if dx >= d - 2 or v <= wall_top + 1 or v >= GROUND - 7:
            return shade(beam, 0.85)
        if spec["storeys"] == 2 and abs(v - (GROUND - 6 - storey)) <= 1:
            return shade(beam, 0.85)
        # A brace across each panel.
        floor_v = GROUND - 6 - storey if spec["storeys"] == 2 and v < GROUND - 6 - storey else GROUND - 6
        top_v = wall_top if floor_v == GROUND - 6 - storey or spec["storeys"] == 1 else GROUND - 6 - storey
        if not windows and abs((v - top_v) - (dx * (floor_v - top_v)) // max(d, 1)) <= 0:
            return shade(beam, 0.85)
        return side_plaster if (dx + v) % 9 else shade(side_plaster, 0.95)

    side(c, x1, d, wall_top, GROUND - 1, east)

    # The front: footing, the framed wall, the floor beam.
    footing(c, x0, x1, GROUND - 6, GROUND - 1, stone)
    plaster_wall(c, x0, x1, wall_top, GROUND - 6, plaster, beam)
    if spec["storeys"] == 2:
        c.fill("rect", (x0 - 1, GROUND - 6 - storey - 1, x1 + 1, GROUND - 6 - storey + 1), beam)
        side(c, x1 + 1, d - 1, GROUND - 6 - storey - 1, GROUND - 6 - storey + 1, lambda dx, v: shade(beam, 0.85))

    # The roof: two slopes running back from the gable end.
    peak = wall_top - (fw // 2 + 3)
    gable_house_roof(c, x0, x1, wall_top, peak, d, roof, kind, seed)
    chimney_at = None
    if spec.get("chimney"):
        cx = mid + d // 2 + 2
        foot = peak - back(cx - mid) + 6
        chimney_at = box_chimney(c, cx, foot, 12, stone, ember=spec.get("ember", False))
    gable_end(c, x0, x1, wall_top, peak, lit, beam, roof)
    if chimney_at:
        CHIMNEYS[(0, seed)] = chimney_at
    if spec.get("dormer") or spec["storeys"] == 2:
        window(c, mid - 3, wall_top - 12, 6, 7, arched=spec.get("dormer", False))
    else:
        c.fill("ellipse", (mid - 2, wall_top - 9, mid + 2, wall_top - 5), C("3a2a1e"))
        c.put(mid, wall_top - 7, glow)

    # Door and windows on the front.
    box = [C("e08aa0"), C("f0d060"), C("c0a0f0"), C("f4f0e8")] if spec.get("box") else None
    shutters = ramp(spec["shutters"], spec["shutters"], spec["shutters"]) if spec.get("shutters") else None
    if spec.get("sign"):
        door_x = x0 + 5
        window(c, x1 - 13, GROUND - 6 - 16, 8, 9, shutters=shutters, box=box)
    elif fw >= 40:
        door_x = mid - 5
        for wx in (x0 + 4, x1 - 12):
            window(c, wx, GROUND - 6 - 15, 7, 9, shutters=None, box=box)
    else:
        door_x = x0 + 5
        window(c, x1 - 13, GROUND - 6 - 16, 8, 9, shutters=shutters, box=box)
    door(c, door_x, GROUND - 6, 10, 16, arched=spec["roof"] != "thatch")
    if spec["storeys"] == 2:
        for wx in ((x0 + 5, x1 - 13) if fw >= 38 else (mid - 4,)):
            window(c, wx, GROUND - 6 - storey - 15, 8, 9, box=box)
    if spec.get("porch"):
        px0, px1 = door_x - 4, door_x + 14
        c.shade("poly", [(px0 - 2, GROUND - 25), (px1 + 2, GROUND - 25), (px1, GROUND - 21), (px0, GROUND - 21)], roof, dither=False)
        box_top(c, px0 - 2, px1 + 2, GROUND - 25, 3, [roof[0]] * 3)
        for px in (px0, px1 - 1):
            c.fill("rect", (px, GROUND - 21, px + 1, GROUND - 6), C("5a3e28"))
    if spec.get("sign"):
        sx = x1 + 1
        c.fill("line", (sx, GROUND - 29, sx + 9, GROUND - 34), C("3a2a1e"))
        c.shade("rect", (sx + 3, GROUND - 31, sx + 12, GROUND - 23), ramp("c8a070", "a07c50", "6e5434"), dither=False)
        mark = {"inn": C("e8c060"), "smith": C("9aa4b0"), "bakery": C("e8b070")}[spec["sign"]]
        c.fill("ellipse", (sx + 5, GROUND - 29, sx + 9, GROUND - 25), mark)
    if spec.get("vines"):
        vines(c, x0, x1, wall_top + 2, GROUND - 6, seed)
    c.outline()
    return c.img


# ------------------------------------------------------------------ elves
ELF_ROOFS = [ramp("8ac08a", "5e9a68", "3a6a48"), ramp("7ac0b8", "4e9a94", "2e6a6a"), ramp("c8d4dc", "9aa8b8", "6a7888"),
             ramp("e0b060", "c08a3a", "8a5a24"), ramp("a8c870", "7a9e4a", "4e7030")]
ELF = [dict(form=f, roof=r, w=w) for f, r, w in [
    ("hall", 0, 60), ("dome", 1, 50), ("spire", 2, 44), ("tiers", 0, 58), ("roots", 4, 52),
    ("hall", 3, 66), ("dome", 2, 46), ("spire", 1, 40), ("tiers", 4, 62), ("roots", 0, 48),
    ("crescent", 1, 64), ("hall", 2, 56), ("spire", 3, 46), ("dome", 4, 54), ("crescent", 0, 60)]]


def _curve(a, b, n=10, power=1.7, curl=3):
    """Points along an elven eave from corner `a` up to the peak `b`: low and
    flat by the corner, sweeping up steeply near the top, the corner itself
    curled up a little."""
    pts = []
    for k in range(n + 1):
        t = k / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * (t ** power)
        if k == 0:
            y -= curl
        pts.append((round(x), round(y)))
    return pts


def leaf_shingles(c, pts, colours, lit=True):
    """Rounded leaf shingles laid in rows over the pixels `pts`."""
    inside = set(pts)
    ys = [p[1] for p in pts]
    xs = [p[0] for p in pts]
    dark = shade(colours[2] if not lit else colours[1], 0.82)
    light = colours[0] if lit else colours[1]
    for row, y in enumerate(range(min(ys) + 3, max(ys) + 1, 4)):
        for x in range(min(xs) + (row % 2) * 2, max(xs) + 1, 4):
            for (dx, dy, tone) in ((0, 0, 2), (3, 0, 2), (1, 1, 2), (2, 1, 2), (1, -2, 0)):
                if (x + dx, y + dy) in inside:
                    c.put(x + dx, y + dy, dark if tone == 2 else light)


def elf_roof(c, x0, x1, base, height, d, colours, apex_shift=0, curl=3, tip=True):
    """A sweeping elven hip roof over a body x0..x1 wide and `d` deep: the
    front face in the light, the east face in shade, the peak over the
    middle of the body, its eaves curled up at the corners."""
    fl = (x0 - 6, base)
    fr = (x1 + 6, base)
    br = (x1 + 6 + d, base - back(d))
    apex = ((x0 + x1 + d) // 2 + apex_shift, base - back(d) // 2 - height)
    left = _curve(fl, apex, curl=curl)
    right = _curve(fr, apex, curl=curl)
    far = _curve(br, apex, curl=curl)
    east = c.shade("poly", right + far[::-1] + [(br[0], br[1] + 2), (fr[0], fr[1] + 2)],
                   [colours[1], colours[2], shade(colours[2], 0.85)], dither=False)
    leaf_shingles(c, east, colours, lit=False)
    front = c.shade("poly", left + right[::-1] + [(fr[0], fr[1] + 2), (fl[0], fl[1] + 2)], colours, dither=False)
    leaf_shingles(c, front, colours, lit=True)
    # The hip where the two faces meet, and the curled eave tips.
    c.fill("line", (fr[0], fr[1] - curl, apex[0], apex[1]), shade(colours[0], 1.12), 1)
    for (x, y) in (fl, fr, br):
        c.put(x, y - curl - 1, shade(colours[0], 1.15))
    if tip:
        c.fill("line", (apex[0], apex[1], apex[0], apex[1] - 7), C("d8c890"), 1)
        c.put(apex[0], apex[1] - 8, C("fff0b0"))
    return apex


def elf_house(spec, seed):
    """An elven house of pale birch and living wood: a sweeping roof of leaf
    shingles over a body with arched, softly glowing windows; some up on
    their own roots, some round under a dome, some tall under a spire."""
    c = Canvas(W, H)
    w = spec["w"]
    form = spec["form"]
    roof = ELF_ROOFS[spec["roof"]]
    birch = ramp("f4f0e6", "dcd6c8", "aca698")
    living = ramp("a88a62", "7e6444", "52402a")
    glow = C("b8f0e8")
    d = max(14, round(w * 0.34))
    fw = w - d
    x0 = 64 - w // 2
    x1 = x0 + fw
    mid = (x0 + x1) // 2
    c.shadow(64 + 3, GROUND - back(d) // 2, w // 2 + 8, back(d) // 2 + 4)
    base = GROUND
    if form == "roots":
        # Up on its own roots: a trunk below, roots splaying into the ground.
        base = GROUND - 22
        tx = (x0 + x1 + d) // 2 - 4
        c.shade("rect", (tx, base - back(d) // 2, tx + 8, GROUND - 3), living, light=(-1.0, 0.0), dither=False)
        for dx, dy in ((-16, 0), (-8, 1), (8, 0), (15, -3), (4, -6)):
            c.shade("line", (tx + 4, base + 6, tx + 4 + dx, GROUND - 2 + dy), living, width=3, dither=False)
        c.fill("line", (tx - 6, base + 2, tx - 6, GROUND - 4), C("8a6a44"), 1)
        for k in range(4):
            c.fill("rect", (tx - 7, base + 4 + k * 4, tx - 5, base + 4 + k * 4), C("6a5034"))
    if form == "dome":
        # A round house: walls curving away, a dome of shingles over them.
        cx = 64 + 2
        rx = w // 2 - 2
        wall_top = base - 22
        c.shade("ellipse", (cx - rx, base - 8, cx + rx, base + 1), [birch[1], birch[2], shade(birch[2], 0.8)], dither=False)
        c.shade("rect", (cx - rx, wall_top, cx + rx, base - 4), birch, light=(-1.0, 0.0))
        for x in range(cx - rx + 3, cx + rx, 4):
            c.fill("line", (x, wall_top + 2, x, base - 3 - (abs(x - cx) * 4) // max(rx, 1)), shade(birch[2], 0.85))
        dome = c.shade("ellipse", (cx - rx - 3, wall_top - rx + 2, cx + rx + 3, wall_top + 8), roof, light=(-0.7, -0.7), dither=False)
        leaf_shingles(c, dome, roof)
        for dx in (-rx // 2, 0, rx // 2):
            c.fill("line", (cx + dx // 3, wall_top - rx + 3, cx + dx, wall_top + 7), shade(roof[2], 0.7))
        c.fill("line", (cx, wall_top - rx + 2, cx, wall_top - rx - 5), C("d8c890"))
        door(c, cx - 8, base - 1, 10, 17, wood=living, round_top=True)
        for wx in (cx - rx + 4, cx + 6):
            window(c, wx, base - 19, 6, 9, frame=living[2], glow=glow if wx < cx else shade(glow, 0.85), arched=True)
        vines(c, cx - rx + 2, cx + rx - 2, wall_top + 2, base - 4, seed)
        lantern(c, cx - rx - 3, base - 22, C("c8fff0"))
        c.outline()
        return c.img

    tall = form == "spire"
    wall_top = base - (26 if not tall else 38)
    # The east side, then the front, of birch boards.
    windows = [(d // 2 - 3, base - 20)]
    if tall:
        windows.append((d // 2 - 3, wall_top + 6))

    def east(dx, v):
        for (wx, wy) in windows:
            if wx - 1 <= dx <= wx + 6 and wy - 3 <= v <= wy + 10:
                ry = v - (wy + 1)
                arch = ry >= 0 or (dx - (wx + 2.5)) ** 2 / 12.0 + (ry ** 2) / 9.0 <= 1.0
                if arch:
                    edge = dx in (wx - 1, wx + 6) or v == wy + 10 or (ry < 0 and (dx - (wx + 2.5)) ** 2 / 8.0 + (ry ** 2) / 5.0 > 1.0)
                    return living[2] if edge else (glow if dx < wx + 3 else shade(glow, 0.85))
        if dx >= d - 3:
            return living[1] if dx < d - 1 else living[2]
        return shade(birch[2], 0.92) if dx % 4 == 3 else shade(birch[1], 0.86)

    side(c, x1, d, wall_top, base - 1, east)
    plank_wall(c, x0 + 2, x1, wall_top, base - 1, birch)
    # Living posts curving up the corners into the eaves.
    for x, lean in ((x0 + 1, -1), (x1 - 2, 1)):
        c.shade("line", (x, base, x, wall_top - 2), living, width=3, dither=False)
        c.fill("line", (x, wall_top - 2, x + lean * 5, wall_top - 7), living[1], 2)
    if form == "tiers":
        elf_roof(c, x0 + 2, x1 - 2, wall_top + 2, 8, d, roof, tip=False)
        elf_roof(c, x0 + 10, x1 - 10, wall_top - 10, 12, d - 4, roof)
    elif form == "crescent":
        apex = elf_roof(c, x0, x1, wall_top + 2, 16, d, roof, apex_shift=-fw // 4, curl=6, tip=False)
        lantern(c, x1 + 8, wall_top - 2, C("c8fff0"))
    else:
        elf_roof(c, x0, x1, wall_top + 2, 34 if tall else 20, d, roof)
    # Arched windows with a soft glow, a round door of living wood.
    door(c, mid - 5, base - 1, 10, 17, wood=living, round_top=True)
    if fw >= 36:
        for wx in (x0 + 6, x1 - 12):
            window(c, wx, base - 20, 6, 10, frame=living[2], glow=glow, arched=True)
    else:
        window(c, x0 + 5, base - 20, 5, 10, frame=living[2], glow=glow, arched=True)
    if tall:
        window(c, mid - 3, wall_top + 5, 6, 8, frame=living[2], glow=glow, arched=True)
    vines(c, x0 + 2, x1 - 2, wall_top, base - 2, seed)
    lantern(c, x0 - 2, base - 22, C("c8fff0"))
    if form == "roots":
        # A little stair up to the door.
        for k in range(3):
            c.fill("rect", (mid - 6 - k * 3, base + 2 + k * 6, mid + 2 - k * 3, base + 3 + k * 6), living[1])
    c.outline()
    return c.img


# ------------------------------------------------------------------ dwarves
DWARF_STONES = [ramp("a8a4a0", "84807c", "5c5854"), ramp("b8a088", "94806a", "6a5a48"), ramp("b8846a", "94644e", "6a4434"),
                ramp("9a9aa8", "767684", "50505c")]
DWARF = [dict(form=f, stone=s, w=w) for f, s, w in [
    ("hall", 0, 70), ("hill", 1, 64), ("forge", 2, 66), ("tower", 3, 44), ("hall", 1, 60),
    ("turf", 0, 62), ("hill", 2, 58), ("forge", 0, 72), ("tower", 1, 48), ("turf", 3, 66),
    ("hall", 2, 74), ("hill", 3, 60), ("forge", 1, 62), ("turf", 2, 56), ("tower", 0, 50)]]


def hip_roof(c, x0, x1, base, height, d, colours, kind="slate", seed=0):
    """A low hipped roof over a box x0..x1 wide and `d` deep, its ridge
    running across: the long front slope, the east hip in shade, a sliver of
    the west hip in the light. Slates in rows, or turf with tufts of grass."""
    fl, fr = (x0 - 3, base), (x1 + 3, base)
    br, bl = (x1 + 3 + d, base - back(d)), (x0 - 3 + d, base - back(d))
    inset = max(d // 2, 6)
    ridge_y = base - back(d) // 2 - height
    r1 = (x0 - 3 + d // 2 + inset, ridge_y)
    r2 = (x1 + 3 + d // 2 - inset, ridge_y)
    west = c.shade("poly", [fl, r1, bl], [colours[0]] * 3, dither=False)
    east = c.shade("poly", [fr, r2, br], [colours[2]] * 3, dither=False)
    front = c.shade("poly", [fl, r1, r2, fr], [colours[1]] * 3, dither=False)
    r = random.Random(seed)
    if kind == "turf":
        for pts, tone in ((front, colours[0]), (east, colours[1]), (west, colours[0])):
            for (x, y) in pts:
                if r.random() < 0.12:
                    c.put(x, y, tone if r.random() < 0.6 else shade(colours[2], 0.8))
        for x in range(r1[0], r2[0] + 1, 2):
            c.put(x, ridge_y - 1, C("a8cc6a"))
            if r.random() < 0.4:
                c.put(x, ridge_y - 2, C("c8e080"))
        for x in range(fl[0] + 1, fr[0], 3):
            c.put(x, base + 1 + (x % 2), C("7aa04e"))
    else:
        for y in range(ridge_y + 3, base + 1, 3):
            t = (y - ridge_y) / max(base - ridge_y, 1)
            a = round(r1[0] + (fl[0] - r1[0]) * t)
            b = round(r2[0] + (fr[0] - r2[0]) * t)
            c.fill("line", (a + 1, y, b - 1, y), shade(colours[2], 0.85), 1)
            for x in range(a + 2 + (y // 3) % 2 * 2, b - 1, 4):
                c.put(x, y - 1, shade(colours[2], 0.9))
        for k in range(3, 30, 3):
            t = k / 30
            px = round(fr[0] + (r2[0] - fr[0]) * t)
            py = round(fr[1] + (r2[1] - fr[1]) * t)
            dx = round(d * (1 - t) * 0.9)
            if dx > 1:
                c.fill("line", (px, py, px + dx, py - back(dx)), shade(colours[2], 0.75), 1)
        c.fill("line", (fl[0], fl[1], fr[0], fr[1]), shade(colours[2], 0.7), 1)
    # The ridge and the hips.
    c.fill("line", (r1[0], ridge_y, r2[0], ridge_y), shade(colours[0], 1.15), 1)
    c.fill("line", (fr[0], fr[1], r2[0], r2[1]), shade(colours[0], 1.05), 1)
    c.fill("line", (fl[0], fl[1], r1[0], r1[1]), shade(colours[0], 1.1), 1)
    return r1, r2


def stone_side(stone, d, v_top, courses=None):
    """The paint for a stone side face: courses of dressed blocks, quoins at
    the far corner, all a shade darker than the front."""
    r = random.Random(d * 31 + v_top)
    joints = {}

    def paint(dx, v):
        row = (v - v_top) // 5
        if row not in joints:
            joints[row] = r.randrange(0, 5)
        if dx >= d - 3:
            return shade(stone[1], 0.86) if (v // 6) % 2 else shade(stone[2], 0.95)
        if (v - v_top) % 5 == 4:
            return shade(stone[2], 0.62)
        if (dx + joints[row]) % 7 == 0:
            return shade(stone[2], 0.66)
        return shade(stone[1], 0.82) if (dx + v) % 11 else shade(stone[1], 0.76)
    return paint


def dwarf_house(spec, seed):
    """A dwarven house of dressed stone: deep warm windows, an iron-banded
    door under carved runes, low slate or turf roofs over thick walls, forges
    with ember-lit chimneys, square towers and halls dug into the hill."""
    c = Canvas(W, H)
    w = spec["w"]
    stone = DWARF_STONES[spec["stone"]]
    form = spec["form"]
    iron = C("4a4e56")
    warm = C("ffb860")
    if form == "hill":
        # Dug into the hillside: a grassy mound lit from the left, a stone
        # face cut into it with a deep doorway.
        x0, x1 = 64 - w // 2, 64 + w // 2
        c.shadow(66, GROUND - 2, w // 2 + 10, 6)
        grass = ramp("7aa04e", "5a8040", "3c5c30")
        mound = c.shade("ellipse", (x0 - 10, GROUND - 52, x1 + 14, GROUND + 14), grass, light=(-0.8, -0.6))
        r = random.Random(seed)
        for (x, y) in mound:
            if y < GROUND - 1 and r.random() < 0.06:
                c.put(x, y, C("8ab858") if x < 64 else C("4a7038"))
        for y in range(GROUND - 1, GROUND + 15):
            for x in range(0, W):
                if (x, y) in c.filled:
                    c.img.putpixel((x, y), (0, 0, 0, 0))
                    c.filled.discard((x, y))
        # The cut stone face, a little set into the slope.
        side(c, 64 + 18, 5, GROUND - 30, GROUND - 1, stone_side(stone, 5, GROUND - 30))
        stone_wall(c, 64 - 18, 64 + 18, GROUND - 28, GROUND - 1, stone)
        c.shade("ellipse", (64 - 20, GROUND - 36, 64 + 20, GROUND - 20), stone, dither=False)
        for k in range(7):
            c.put(64 - 6 + k * 2, GROUND - 31, C("e8c060") if k % 2 else shade(stone[2], 0.7))
        door(c, 64 - 7, GROUND - 1, 14, 18, iron=True, round_top=True)
        window(c, 64 - 16, GROUND - 18, 5, 6, frame=iron, glow=warm)
        window(c, 64 + 11, GROUND - 18, 5, 6, frame=iron, glow=warm)
        CHIMNEYS[(2, seed)] = box_chimney(c, x1 - 4, GROUND - 40, 12, stone)
        c.outline()
        return c.img

    d = max(16, round(w * 0.36)) if form != "tower" else 18
    fw = w - d
    x0 = 64 - w // 2
    x1 = x0 + fw
    mid = (x0 + x1) // 2
    height = 34 if form != "tower" else 60
    top = GROUND - height
    c.shadow(64 + 4, GROUND - back(d) // 2, w // 2 + 8, back(d) // 2 + 4)
    # The east wall, then the front, heavy blocks with corner quoins.
    east = stone_side(stone, d, top)
    windows = [] if d < 16 else [(d // 2 - 3, GROUND - 24)]
    if form == "tower":
        windows.append((d // 2 - 3, top + 10))

    def east_wall(dx, v):
        for (wx, wy) in windows:
            colour = side_window(dx, v, wx, wy, 6, 7, warm, iron)
            if colour is not None:
                return colour
        return east(dx, v)

    side(c, x1, d, top, GROUND - 1, east_wall)
    stone_wall(c, x0, x1, top, GROUND - 1, stone)
    for x in (x0, x1 - 4):
        for y in range(top, GROUND, 6):
            c.shade("rect", (x, y, x + 4, y + 4), [stone[0], stone[0], stone[1]], dither=False)
    chimney_at = None
    if form == "tower":
        # A flat roof walked behind battlements on the front and east.
        box_top(c, x0, x1, top, d, [shade(stone[1], 0.9)] * 3)
        for k in range(2, d, 4):
            c.fill("line", (x0 + k, top - back(k), x1 + k, top - back(k)), shade(stone[2], 0.8), 1)
        for x in range(x0 - 1, x1, 6):
            c.shade("rect", (x, top - 6, x + 3, top), stone, dither=False)
        for k in range(3, d, 5):
            yy = top - back(k)
            c.shade("rect", (x1 + k - 1, yy - 6, x1 + k + 1, yy), [stone[1], stone[2], stone[2]], dither=False)
        c.fill("rect", (x0 - 1, top, x1 + 1, top + 1), shade(stone[2], 0.7))
        # A banner pole on the roof.
        px = x0 + fw // 2 + d // 2
        py = top - back(d) // 2
        c.fill("line", (px, py, px, py - 18), C("5a4a3a"))
        c.fill("poly", [(px + 1, py - 18), (px + 9, py - 15), (px + 1, py - 12)], C("c04a3a"))
    elif form == "turf":
        hip_roof(c, x0, x1, top + 2, 12, d, ramp("8ab05a", "668a44", "466a30"), kind="turf", seed=seed)
    else:
        r1, r2 = hip_roof(c, x0, x1, top + 2, 12, d, ramp("6a6e7a", "4e525e", "343842"), seed=seed)
        if form == "forge":
            chimney_at = box_chimney(c, r2[0] - 6, r2[1] + 6, 20, stone, ember=True)
    if chimney_at:
        CHIMNEYS[(2, seed)] = chimney_at
    if form == "forge":
        # The forge mouth glowing on the front.
        c.fill("rect", (x0 + 5, GROUND - 14, x0 + 15, GROUND - 6), C("2a1a14"))
        c.fill("rect", (x0 + 6, GROUND - 10, x0 + 14, GROUND - 7), C("ff8a30"))
        c.put(x0 + 9, GROUND - 9, C("ffe080"))
        c.fill("rect", (x0 + 4, GROUND - 16, x0 + 16, GROUND - 15), shade(stone[2], 0.6))
    door_x = mid - 7 if form != "forge" else x1 - 18
    door(c, door_x, GROUND - 1, 14, 19, wood=ramp("7a5434", "5a3c24", "3a2616"), iron=True, round_top=True)
    if form != "forge" and fw >= 40:
        for wx in (x0 + 6, x1 - 12):
            window(c, wx, GROUND - 24, 6, 7, frame=iron, glow=warm)
    if form == "tower":
        window(c, mid - 3, top + 10, 6, 7, frame=iron, glow=warm)
        window(c, mid - 3, top + 26, 6, 7, frame=iron, glow=warm)
    # Carved runes over the door, a shield banner beside it.
    for k in range(5):
        c.put(door_x + 3 + k * 2, GROUND - 24, C("e8c060") if k % 2 else shade(stone[2], 0.7))
    bx = x1 + 3
    by = GROUND - 30 - 2
    c.shade("poly", [(bx, by), (bx + 6, by - 3), (bx + 6, by + 5), (bx + 3, by + 9), (bx, by + 8)], ramp("c04a3a", "9a3428", "6a2018"), dither=False)
    c.put(bx + 3, by + 3, C("e8c060"))
    c.outline()
    return c.img


# ------------------------------------------------------------------ goblins
def goblin_tent(kind, seed):
    c = Canvas(W, H)
    r = random.Random(seed)
    hides = [ramp("b89a6a", "947850", "6a5434"), ramp("8a7a5a", "6a5c42", "4a4030"), ramp("a0624a", "7e4836", "543024")]
    pole = ramp("8a6a44", "6a4e30", "4a3420")
    c.shadow(64, GROUND, 34 if kind != "leader" else 54, 5)
    if kind == "cone":
        c.shade("poly", [(36, GROUND), (64, GROUND - 56), (92, GROUND)], hides[0], dither=False)
        for (px, py) in ((48, GROUND - 22), (70, GROUND - 34), (78, GROUND - 12)):
            c.shade("rect", (px, py, px + 9, py + 7), hides[r.randrange(3)], dither=False)
            c.fill("rect", (px, py, px + 9, py), C("3a2a1a"))
        for dx in (-4, 0, 4):
            c.fill("line", (64, GROUND - 56, 64 + dx * 2, GROUND - 66), pole[1], 1)
        c.fill("poly", [(58, GROUND), (64, GROUND - 22), (70, GROUND)], C("1e1610"))
    elif kind == "ridge":
        c.shade("poly", [(30, GROUND), (44, GROUND - 38), (84, GROUND - 38), (98, GROUND)], hides[1], dither=False)
        c.shade("poly", [(30, GROUND), (44, GROUND - 38), (58, GROUND)], hides[0], dither=False)
        c.fill("poly", [(38, GROUND), (44, GROUND - 22), (50, GROUND)], C("1e1610"))
        for x in range(46, 84, 6):
            c.fill("line", (x, GROUND - 37, x + 3, GROUND - 2), C("3a2a1a"))
    elif kind == "lean":
        c.shade("poly", [(32, GROUND), (40, GROUND - 40), (96, GROUND - 28), (96, GROUND)], hides[2], dither=False)
        c.fill("line", (40, GROUND - 40, 40, GROUND), pole[1], 2)
        c.fill("line", (96, GROUND - 28, 96, GROUND), pole[1], 2)
        c.shade("ellipse", (54, GROUND - 14, 74, GROUND), ramp("6a6a6a", "4a4a4a", "2e2e2e"), dither=False)
        c.fill("rect", (60, GROUND - 10, 68, GROUND - 4), C("ff8a30"))
    elif kind == "yurt":
        c.shade("poly", [(28, GROUND), (30, GROUND - 22), (44, GROUND - 40), (64, GROUND - 46), (84, GROUND - 40), (98, GROUND - 22), (100, GROUND)], hides[0], dither=False)
        for x in range(34, 96, 8):
            c.fill("line", (x, GROUND - 40, x + 2, GROUND - 4), C("5a4030"))
        c.fill("rect", (58, GROUND - 22, 70, GROUND - 4), C("1e1610"))
    else:
        # The leader's tent: tall, striped, hung with skulls and a banner.
        c.shade("poly", [(8, GROUND), (32, GROUND - 52), (64, GROUND - 92), (96, GROUND - 52), (120, GROUND)], hides[2], dither=False)
        for k in range(4):
            c.fill("poly", [(14 + k * 28, GROUND), (64, GROUND - 92), (26 + k * 28, GROUND)], shade(C("6a3a2a"), 1.0))
        c.fill("poly", [(52, GROUND), (64, GROUND - 34), (76, GROUND)], C("1e1610"))
        c.fill("line", (64, GROUND - 92, 64, GROUND - 112), pole[1], 2)
        c.fill("poly", [(65, GROUND - 112), (82, GROUND - 106), (65, GROUND - 100)], C("4a8a3a"))
        for (sx, sy) in ((30, GROUND - 40), (98, GROUND - 40)):
            c.fill("ellipse", (sx - 3, sy - 3, sx + 3, sy + 3), C("e8e0cc"))
            c.put(sx - 1, sy, C("1a1410"))
            c.put(sx + 1, sy, C("1a1410"))
        for x in (6, 120):
            c.fill("line", (x, GROUND, x, GROUND - 30), pole[1], 2)
            c.fill("ellipse", (x - 3, GROUND - 34, x + 3, GROUND - 28), C("e8e0cc"))
    c.outline()
    return c.img


# ------------------------------------------------------------------ castle
def castle():
    cw, ch = 256, 224
    c = Canvas(cw, ch)
    ground = ch - 4
    stone = ramp("b4b0bc", "8e8a98", "64606e")
    roof = ramp("6a7ab8", "4a5a94", "303c6a")
    c.shadow(128, ground, 120, 6)
    # The keep behind.
    stone_wall(c, 84, 172, 40, ground - 40, stone)
    flat_battlement(c, 84, 172, 40, stone)
    for wx in (98, 122, 146):
        window(c, wx, 60, 8, 12, frame=C("3a3640"), arched=True)
    # Curtain wall and gatehouse in front.
    stone_wall(c, 30, 226, ground - 70, ground - 1, stone)
    flat_battlement(c, 30, 226, ground - 70, stone)
    c.shade("ellipse", (106, ground - 52, 150, ground - 20), ramp("3a3640", "2a2630", "1a1820"), dither=False)
    c.fill("rect", (106, ground - 36, 150, ground - 1), C("1a1820"))
    for x in range(108, 150, 5):
        c.fill("rect", (x, ground - 48, x + 1, ground - 10), C("5a5660"))
    for y in range(ground - 44, ground - 10, 6):
        c.fill("rect", (108, y, 148, y), C("5a5660"))
    # Two round towers with conical roofs and banners.
    for tx in (14, 210):
        stone_wall(c, tx, tx + 32, ground - 100, ground - 1, stone)
        c.shade("poly", [(tx - 4, ground - 100), (tx + 16, ground - 146), (tx + 36, ground - 100)], roof, dither=False)
        for y in range(ground - 140, ground - 100, 4):
            c.fill("rect", (tx + 16 - (y - (ground - 146)) // 2, y, tx + 16 + (y - (ground - 146)) // 2, y), shade(roof[2], 0.85))
        c.fill("line", (tx + 16, ground - 146, tx + 16, ground - 160), C("5a4a3a"), 1)
        c.fill("poly", [(tx + 17, ground - 160), (tx + 30, ground - 156), (tx + 17, ground - 151)], C("c03a3a"))
        window(c, tx + 12, ground - 80, 8, 12, frame=C("3a3640"), arched=True)
    # Banners on the curtain wall.
    for bx in (60, 186):
        c.shade("rect", (bx, ground - 64, bx + 10, ground - 38), ramp("d04a4a", "a8343a", "70202a"), dither=False)
        c.fill("ellipse", (bx + 2, ground - 58, bx + 8, ground - 52), C("e8c060"))
    c.outline()
    return c.img


def main():
    rows = [[human_house(s, i) for i, s in enumerate(HUMAN)],
            [elf_house(s, i) for i, s in enumerate(ELF)],
            [dwarf_house(s, i) for i, s in enumerate(DWARF)],
            [goblin_tent(k, i) for i, k in enumerate(["cone", "ridge", "lean", "yurt", "leader"])]]
    sheet = Image.new("RGBA", (W * 15, H * len(rows)), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for k, img in enumerate(row):
            sheet.paste(img, (k * W, r * H))
    sheet.save(os.path.join(ROOT, "houses.png"))
    castle().save(os.path.join(ROOT, "castle.png"))
    lines = ["extends RefCounted", "## Written by tools/generate_houses.py: where smoke rises from each house's", "## chimney, by \"people,variant\", in pixels from the frame's centre.", "", "const CHIMNEYS := {"]
    for (people, variant), (x, y) in sorted(CHIMNEYS.items()):
        lines.append('\t"%d,%d": Vector2(%d, %d),' % (people, variant, x - W // 2, y - H // 2))
    lines.append("}")
    with open(os.path.join(ROOT, "..", "..", "scripts", "world", "house_art.gd"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("houses: 15 human, 15 elf, 15 dwarf, 5 goblin tents; a castle")


if __name__ == "__main__":
    main()
