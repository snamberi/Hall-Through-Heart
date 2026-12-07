#!/usr/bin/env python3
"""The peoples' buildings, drawn pixel by pixel at the size they stand in the
world: 256 x 256 frames shown at scale 1, never stretched, so a house's
pixels are the same size as a person's and its door stands taller than you.

Each building is seen as it stands: its front square on, its east side going
back up the screen (two pixels across for each one up), its roof from above,
the light from the upper left. Side walls and roof slopes are painted flat
first and then laid onto their slant, so they carry the same detail as the
fronts (stone courses, beams, windows, tiles, shingles).

Three ways of building, fifteen houses each:
  human  timber frames over plaster on a stone footing, the gable to you,
         tiled, slated or thatched roofs, chimneys, shutters, flower boxes,
         porches, signs, stair towers and woodsheds
  elf    pale birch and living wood, roofs that sweep up to a finial in
         rows of leaf shingles, their eaves curling up at the corners and
         hung with lanterns; domes, spires, tiers, crescent roofs, and
         houses raised up on their own roots
  dwarf  dressed stone with heavy quoins, iron-banded doors under runes,
         low hipped slate or turf roofs, forges, battlemented towers, and
         halls dug into the hill
and the goblins' camp: four patchwork tents and the leader's great tent; and
a castle for the villages that have a king.

Writes assets/sprites/houses.png (rows: human, elf, dwarf, goblin tents),
assets/sprites/castle.png and scripts/world/house_art.gd (where each
house's chimney, door and walls are).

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
W = H = 256
GROUND = 248
# The art's ground row stands this far below the prop's own position.
FOOT = 14

# Filled in as the houses are drawn, by (people, variant), in frame pixels.
CHIMNEYS = {}
DOORS = {}
FOOTPRINTS = {}

WOOD_DARK = C("3a2a1e")
BEAM = C("4a3424")
IRON = C("44484f")


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


def back(dx):
    """How far up the screen a point `dx` along a side face has gone."""
    return (dx + 1) // 2


class Face(Canvas):
    """A canvas that also remembers which pixels give off light (window
    glass, embers), so that laying it onto a shaded side keeps them bright."""

    def __init__(self, w, h):
        super().__init__(w, h)
        self.glow = set()

    def lit(self, x, y, colour):
        self.put(x, y, colour)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.glow.add((int(x), int(y)))


def paste_side(c, x, top, face, k=0.78):
    """Lays a flat face onto the east side going back from column `x`, its
    top row at `top`: darker, and a little darker still further back."""
    for (u, v) in face.filled:
        colour = face.img.getpixel((u, v))
        if colour[3] == 0:
            continue
        if (u, v) not in face.glow:
            colour = shade(colour, k - 0.06 * u / max(face.w, 1))
        c.put(x + u, top + v - back(u), colour)
        if (u, v) in face.glow:
            c.glow.add((x + u, top + v - back(u)))


def plane(c, a, b, d, tex):
    """A roof plane whose front edge runs from `a` to `b` and which goes `d`
    back: every pixel on it is painted by tex(s, u, length), `s` pixels down
    the slope from `a` and `u` back."""
    ax, ay = a
    bx, by = b
    length = math.hypot(bx - ax, by - ay)
    ex, ey = (bx - ax) / length, (by - ay) / length
    den = ey + ex / 2
    xs = [ax, bx, ax + d, bx + d]
    ys = [ay, by, ay - d / 2, by - d / 2]
    for y in range(int(min(ys)) - 1, int(max(ys)) + 2):
        for x in range(int(min(xs)) - 1, int(max(xs)) + 2):
            s = (y - ay + (x - ax) / 2) / den
            u = x - ax - ex * s
            if -0.5 <= s <= length + 0.5 and -0.5 <= u <= d + 0.5:
                colour = tex(s, u, length)
                if colour is not None:
                    c.put(x, y, colour)


def _h(*k):
    return random.Random(hash(k)).random()


# ------------------------------------------------------------------ parts
def blocks(c, x0, x1, y0, y1, stone, seed, rows=(8, 7), sizes=(12, 22), lip=True):
    """Dressed stone in courses: each block its own tone, lit on its top and
    left, mortar beneath and between."""
    r = random.Random(seed)
    y = y0
    row = 0
    while y <= y1:
        h = rows[row % len(rows)]
        bottom = min(y + h - 1, y1)
        x = x0 - (r.randrange(3, sizes[0]) if row % 2 else 0)
        while x <= x1:
            bw = r.randrange(*sizes)
            a, b = max(x, x0), min(x + bw - 1, x1)
            if a <= b:
                tone = r.choice([stone[0], stone[1], stone[1], shade(stone[1], 0.93), shade(stone[0], 0.96)])
                c.fill("rect", (a, y, b, bottom), tone)
                c.fill("rect", (a, y, b, y), shade(tone, 1.12))
                c.fill("rect", (a, y, a, bottom), shade(tone, 1.05))
                c.fill("rect", (a, bottom, b, bottom), shade(stone[2], 0.78))
                if b + 1 <= x1:
                    c.fill("rect", (b + 1, y, b + 1, bottom), shade(stone[2], 0.72))
                for _ in range(max(1, (b - a) * (bottom - y) // 28)):
                    c.put(r.randint(a, b), r.randint(y + 1, max(y + 1, bottom - 1)), shade(tone, r.choice((0.88, 1.08))))
            x += bw + 1
        y += h
        row += 1
    if lip:
        c.fill("rect", (x0, y0, x1, y0), shade(stone[0], 1.15))


def planks(c, x0, x1, y0, y1, wood, seed, width=5):
    """Upright boards: each lit on its left edge, a knot here and there."""
    r = random.Random(seed)
    for x in range(x0, x1 + 1, width):
        tone = r.choice([wood[0], wood[1], wood[1], shade(wood[1], 0.94)])
        b = min(x + width - 2, x1)
        c.fill("rect", (x, y0, b, y1), tone)
        c.fill("rect", (x, y0, x, y1), shade(tone, 1.1))
        if b + 1 <= x1:
            c.fill("rect", (b + 1, y0, b + 1, y1), shade(wood[2], 0.8))
        for _ in range((y1 - y0) // 14):
            ky = r.randint(y0 + 2, max(y0 + 2, y1 - 2))
            c.put(x + 2, ky, shade(wood[2], 0.85))


def window(c, x, y, w=14, h=17, frame=None, glass=None, arched=False, shutters=None, box=None, curtains=None, sill=None, lintel=None):
    """A window with its glass alight: frame, mullion and transom, a glint
    on the glass, curtains drawn back, a sill and a lintel; open shutters
    and a flower box if it has them."""
    frame = frame or WOOD_DARK
    glass = glass or (C("fbe6a0"), C("f0c870"), C("d49a50"))
    r = w // 2
    cx = x + (w - 1) / 2

    def inside(xx, yy):
        if not (x <= xx < x + w and y <= yy < y + h):
            return False
        if arched and yy < y + r:
            return ((xx - cx) / (w / 2)) ** 2 + ((yy - (y + r)) / r) ** 2 <= 1.0
        return True

    if lintel is not None:
        c.fill("rect", (x - 3, y - 4 if not arched else y - 2, x + w + 2, y - 3 if not arched else y - 1), lintel)
    for yy in range(y - 3, y + h + 2):
        for xx in range(x - 2, x + w + 2):
            if inside(xx, yy):
                continue
            near = any(inside(xx + dx, yy + dy) for dx in (-2, -1, 0, 1, 2) for dy in (-2, -1, 0, 1, 2) if abs(dx) + abs(dy) <= 2)
            if near:
                c.put(xx, yy, frame if (xx + yy) % 7 else shade(frame, 1.2))
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            if not inside(xx, yy):
                continue
            t = (yy - y) / h
            colour = glass[0] if t < 0.3 else glass[1] if t < 0.72 else glass[2]
            if isinstance(c, Face):
                c.lit(xx, yy, colour)
            else:
                c.put(xx, yy, colour)
    # A glint across the glass.
    for k in range(3):
        if inside(x + 2 + k, y + h - 4 - k):
            c.put(x + 2 + k, y + h - 4 - k, shade(glass[0], 1.12))
    if curtains:
        for yy in range(y + (r if arched else 0), y + h):
            c.put(x, yy, curtains)
            c.put(x + w - 1, yy, shade(curtains, 0.85))
            if yy > y + h // 2:
                c.put(x + 1, yy, curtains)
                c.put(x + w - 2, yy, shade(curtains, 0.85))
    c.fill("rect", (x + w // 2 - 1, y, x + w // 2 - 1, y + h - 1), frame)
    c.fill("rect", (x, y + h // 2, x + w - 1, y + h // 2), frame)
    if sill is not False:
        s = sill or C("8a7a6a")
        c.fill("rect", (x - 3, y + h + 1, x + w + 2, y + h + 2), s)
        c.fill("rect", (x - 3, y + h + 1, x + w + 2, y + h + 1), shade(s, 1.2))
    if shutters:
        sw = w // 2 + 1
        for sx in (x - 3 - sw, x + w + 2):
            c.fill("rect", (sx, y - 1, sx + sw, y + h), shutters[1])
            for k in range(sx, sx + sw + 1, 3):
                c.fill("rect", (k, y - 1, k, y + h), shutters[0])
            c.fill("line", (sx, y + h - 2, sx + sw, y + 2), shutters[2], 1)
            c.fill("rect", (sx, y + 1, sx + sw, y + 2), shutters[2])
            c.fill("rect", (sx, y + h - 3, sx + sw, y + h - 2), shutters[2])
    if box:
        c.fill("rect", (x - 3, y + h + 3, x + w + 2, y + h + 7), C("6a4428"))
        c.fill("rect", (x - 3, y + h + 3, x + w + 2, y + h + 3), C("8a5e3a"))
        c.fill("rect", (x - 3, y + h + 7, x + w + 2, y + h + 7), C("4a2e1c"))
        rr = random.Random(x * 31 + y)
        for k in range(x - 2, x + w + 2, 2):
            c.put(k, y + h + 2, C("4e8a3a"))
            if rr.random() < 0.7:
                c.put(k + rr.choice((0, 1)), y + h + 1 - rr.choice((0, 1)), box[rr.randrange(len(box))])
            if rr.random() < 0.4:
                c.put(k, y + h, C("6aa848"))


def door(c, x, y1, w=18, h=34, wood=None, round_top=True, iron=False, surround=None, step=None):
    """A plank door in its frame: boards lit on their left, iron straps
    and hinges, a ring for a handle, a step before it."""
    wood = wood or ramp("8a5a34", "6a4226", "48301a")
    top = y1 - h
    r = w // 2
    cx = x + (w - 1) / 2

    def inside(xx, yy):
        if not (x <= xx < x + w and top <= yy < y1):
            return False
        if round_top and yy < top + r:
            return ((xx - cx) / (w / 2)) ** 2 + ((yy - (top + r)) / r) ** 2 <= 1.0
        return True

    frame = surround or C("5a3e28")
    for yy in range(top - 3, y1):
        for xx in range(x - 3, x + w + 3):
            if inside(xx, yy):
                continue
            if any(inside(xx + dx, yy + dy) for dx in (-3, -2, -1, 0, 1, 2, 3) for dy in (-3, -2, -1, 0, 1, 2, 3) if abs(dx) + abs(dy) <= 3):
                c.put(xx, yy, frame if (xx * 3 + yy) % 9 else shade(frame, 1.15))
    rr = random.Random(x * 7 + y1)
    for yy in range(top, y1):
        for xx in range(x, x + w):
            if not inside(xx, yy):
                continue
            edge = (xx - x) % 4
            tone = wood[0] if edge == 0 else wood[2] if edge == 3 else wood[1]
            if yy < top + 3:
                tone = shade(tone, 0.8)
            if edge in (1, 2) and rr.random() < 0.05:
                tone = shade(wood[2], 0.9)
            c.put(xx, yy, tone)
    straps = (top + r + 3, y1 - 7) if round_top else (top + 5, y1 - 7)
    for yy in straps:
        for xx in range(x, x + w):
            if inside(xx, yy):
                c.put(xx, yy, IRON if iron else shade(wood[2], 0.7))
                c.put(xx, yy + 1, shade(IRON, 0.8) if iron else shade(wood[2], 0.6))
        if iron:
            for xx in range(x + 2, x + w - 1, 4):
                c.put(xx, yy, C("9aa0aa"))
    hy = (top + y1) // 2 + 2
    c.fill("ellipse", (x + w - 6, hy, x + w - 3, hy + 3), C("c8a040"))
    c.fill("rect", (x + w - 5, hy + 1, x + w - 4, hy + 2), shade(wood[2], 0.6))
    s = step or C("8a8690")
    c.fill("rect", (x - 4, y1, x + w + 3, y1 + 2), s)
    c.fill("rect", (x - 4, y1, x + w + 3, y1), shade(s, 1.2))
    return x + w // 2


def vines(c, x0, x1, y0, y1, seed, count=4):
    r = random.Random(seed)
    for _ in range(count):
        x = r.randrange(x0, x1)
        for y in range(y0, y0 + r.randrange((y1 - y0) // 2, y1 - y0)):
            x += r.choice((-1, 0, 0, 0, 1))
            if x0 <= x <= x1:
                c.put(x, y, C("3e7a32") if y % 3 else C("5e9a44"))
                if r.random() < 0.25:
                    c.put(x + r.choice((-1, 1)), y, C("7ab050"))
                if r.random() < 0.04:
                    c.put(x + 1, y, C("f0e0f0"))


def lantern(c, x, y, glow=C("ffd890"), chain=5):
    c.fill("line", (x, y - chain, x, y - 1), C("3a3430"))
    c.fill("rect", (x - 2, y, x + 2, y), C("3a3430"))
    for yy in range(y + 1, y + 5):
        for xx in (x - 1, x, x + 1):
            if isinstance(c, Face):
                c.lit(xx, yy, glow if xx != x + 1 else shade(glow, 0.85))
            else:
                c.put(xx, yy, glow)
    c.put(x, y + 2, C("ffffff"))
    c.fill("rect", (x - 2, y + 5, x + 2, y + 5), C("3a3430"))


def box_chimney(c, x, foot, height, stone, ember=False, deep=6, width=11):
    """A stone chimney standing on a roof, two faces and a cap. `foot` gives
    the row its front face meets the roof, column by column."""
    top = foot(x) - height
    for xx in range(x, x + width):
        for yy in range(top, foot(xx) + 1):
            c.put(xx, yy, stone[0] if xx < x + 2 else stone[1])
    for yy in range(top + 4, top + height + 6, 5):
        off = 0 if (yy // 5) % 2 else 4
        for xx in range(x, x + width):
            if yy <= foot(xx):
                c.put(xx, yy, shade(stone[2], 0.85))
        for xx in range(x + off, x + width, 7):
            for k in range(4):
                if yy + 1 + k <= foot(xx):
                    c.put(xx, yy + 1 + k, shade(stone[2], 0.9))
    for u in range(deep):
        xx = x + width + u
        for yy in range(top - back(u), foot(x + width - 1) - back(u) - u // 3 + 1):
            c.put(xx, yy, shade(stone[2], 0.95 - 0.02 * u))
    # The cap and the dark mouth.
    for u in range(deep + 1):
        c.fill("rect", (x - 1 + u, top - 2 - back(u), x + width + u, top - back(u)), shade(stone[0], 1.08) if u == 0 else stone[1])
    c.fill("rect", (x + 2, top - 4, x + width + 1, top - 3), C("1e1a18"))
    if ember:
        c.put(x + 5, top - 4, C("ff8a30"))
        c.put(x + 6, top - 4, C("ffd060"))
        c.put(x + 8, top - 3, C("ff8a30"))
    return (x + width // 2 + deep // 2, top - 6)


# ------------------------------------------------------------------ roof skins
def tiles_tex(colours, lit, seed, kind):
    """Clay tiles, slates or thatch on a roof plane, in rows across it."""
    base = colours[0] if lit else colours[1]
    mid = colours[1] if lit else shade(colours[1], 0.88)
    dark = colours[2] if lit else shade(colours[2], 0.86)

    def tex(s, u, length):
        if kind == "thatch":
            layer = int(s // 7)
            f = s - layer * 7
            streak = _h(seed, int(u) // 2, layer)
            colour = base if streak < 0.45 else mid if streak < 0.85 else dark
            if f > 5.5:
                colour = dark
            elif f < 1:
                colour = shade(base, 1.08)
            if s > length - 2.5 and int(u) % 3 == 0:
                return None
            return colour
        row_h = 5 if kind == "tile" else 4
        joint = 8 if kind == "tile" else 6
        row = int(s // row_h)
        f = s - row * row_h
        column = int((u + row * (joint // 2)) // joint)
        g = (u + row * (joint // 2)) % joint
        tint = 1.0 + (_h(seed, row, column) - 0.5) * 0.12
        if f >= row_h - 1:
            return shade(dark, 0.9)
        if g < 1:
            return shade(dark, 0.95)
        colour = base if f < 1.5 else mid
        if kind == "tile" and g > joint - 2.5:
            colour = mid
        return shade(colour, tint)
    return tex


# ------------------------------------------------------------------ humans
HUMAN_ROOFS = {
    "red": (ramp("d87a60", "b05440", "743426"), "tile"), "slate": (ramp("8a94a6", "626c80", "404858"), "slate"),
    "thatch": (ramp("dcbc74", "b8944c", "7e602e"), "thatch"), "blue": (ramp("7894c4", "50689c", "34466e"), "tile"),
    "green": (ramp("84a464", "5e7c4e", "3c5432"), "tile"), "brown": (ramp("aa8460", "80603e", "543c24"), "tile"),
}
HUMAN = [
    dict(w=124, storeys=1, roof="red", plaster="eadfc8", chimney=True, box=True),
    dict(w=132, storeys=1, roof="thatch", plaster="e2d4b6", porch=True),
    dict(w=146, storeys=2, roof="slate", plaster="eee6d6", chimney=True, dormer=True),
    dict(w=118, storeys=1, roof="blue", plaster="dedaca", box=True, shutters="50689c"),
    dict(w=164, storeys=2, roof="red", plaster="e6d6ba", chimney=True, sign="inn", porch=True),
    dict(w=128, storeys=1, roof="brown", plaster="dacaaa", lean=True),
    dict(w=150, storeys=2, roof="green", plaster="eae2ce", shutters="5e7c4e", box=True),
    dict(w=120, storeys=1, roof="thatch", plaster="ecdec2", chimney=True, vines=True),
    dict(w=168, storeys=2, roof="slate", plaster="ded6c6", sign="smith", chimney=True, ember=True),
    dict(w=134, storeys=1, roof="red", plaster="f2e8d4", tower=True),
    dict(w=142, storeys=2, roof="blue", plaster="e2daca", dormer=True, porch=True),
    dict(w=124, storeys=1, roof="brown", plaster="d6c6a6", shutters="8a4a3a", box=True, lean=True),
    dict(w=156, storeys=2, roof="thatch", plaster="e8dabe", chimney=True, sign="bakery"),
    dict(w=114, storeys=1, roof="green", plaster="eee4d2", vines=True, box=True),
    dict(w=152, storeys=2, roof="red", plaster="e4d8c0", tower=True, chimney=True),
]
FLOWERS = [C("e88aa0"), C("f4d860"), C("c8a0f0"), C("f8f4ec"), C("f0a060")]


def timber_face(face, w, h, plaster, beam, storeys, storey, footing_h, stone, seed, braces=True):
    """A timber-framed wall laid out flat: plaster panels with a little
    texture, posts, rails and braces, a stone footing."""
    r = random.Random(seed)
    face.fill("rect", (0, 0, w - 1, h - 1), plaster[1])
    for _ in range(w * h // 14):
        x, y = r.randrange(w), r.randrange(h)
        face.put(x, y, plaster[0] if r.random() < 0.6 else plaster[2])
    wall = h - footing_h
    blocks(face, 0, w - 1, wall, h - 1, stone, seed, rows=(6, 5), sizes=(9, 17))
    rails = [0, wall - 3]
    if storeys == 2:
        rails.append(wall - storey - 2)
    for y in rails:
        face.fill("rect", (0, y, w - 1, y + 2), beam)
        face.fill("rect", (0, y, w - 1, y), shade(beam, 1.25))
    posts = [0, w - 3]
    span = w // max(1, round(w / 26))
    posts += list(range(span, w - 8, span))
    posts = sorted(posts)
    for x in posts:
        face.fill("rect", (x, 0, x + 2, wall - 1), beam)
        face.fill("rect", (x, 0, x, wall - 1), shade(beam, 1.25))
    if braces:
        floors = [(3, wall - 3)] if storeys == 1 else [(3, wall - storey - 2), (wall - storey + 1, wall - 3)]
        for (a, b) in floors:
            for k in range(len(posts) - 1):
                p0, p1 = posts[k], posts[k + 1]
                if p1 - p0 < 12:
                    continue
                if (k + a) % 2:
                    face.fill("line", (p0 + 3, b - 1, p1 - 1, a + 1), beam, 2)
                else:
                    face.fill("line", (p0 + 3, a + 1, p1 - 1, b - 1), beam, 2)
    return posts


def human_house(spec, seed):
    """A timber-framed house with its gable to you."""
    c = Face(W, H)
    w = spec["w"]
    d = round(w * 0.38)
    fw = w - d
    x0 = 128 - w // 2
    x1 = x0 + fw - 1
    mid = (x0 + x1) // 2
    storey = 44
    footing_h = 10
    wall_top = GROUND - footing_h - storey * spec["storeys"]
    lit = C(spec["plaster"])
    plaster = [shade(lit, 1.03), lit, shade(lit, 0.9)]
    stone = ramp("aca6b0", "8a8490", "5e5866")
    roof, kind = HUMAN_ROOFS[spec["roof"]]
    shutters = ramp(spec["shutters"], spec["shutters"], spec["shutters"]) if spec.get("shutters") else None
    if shutters:
        shutters = [shade(shutters[0], 1.15), shutters[1], shade(shutters[2], 0.7)]
    box = FLOWERS if spec.get("box") else None
    curtains = random.Random(seed).choice([C("b04a48"), C("4a6a9a"), C("6a8a4a"), C("a07a3a")])
    c.shadow(128 + d // 3, GROUND - back(d) // 2, w // 2 + 10, back(d) // 2 + 6, 70)

    if spec.get("tower"):
        # A round stair tower at the west corner, its cone roof lit on the left.
        tw = 30
        tx = x0 - tw + 6
        ttop = wall_top - 30
        for x in range(tx, tx + tw):
            t = (x - tx) / (tw - 1)
            k = 1.08 - 0.35 * t if t > 0.2 else 0.95 + 0.6 * t
            for y in range(ttop, GROUND - 1 + int(3 * math.sin(math.pi * t))):
                row = (y - ttop) // 7
                joint = (x + row * 5) % 11 == 0 or (y - ttop) % 7 == 6
                c.put(x, y, shade(stone[2] if joint else stone[1], k))
        window(c, tx + tw // 2 - 4, ttop + 14, 8, 14, arched=True, sill=False)
        window(c, tx + tw // 2 - 4, ttop + 48, 8, 14, arched=True, sill=False)
        apex = (tx + tw // 2, ttop - 44)
        for x in range(tx - 4, tx + tw + 4):
            t = (x - (tx - 4)) / (tw + 7)
            edge_y = ttop + 2 + int(3 * math.sin(math.pi * t))
            top_y = apex[1] + abs(x - apex[0]) * 44 / (tw / 2 + 4)
            for y in range(int(top_y), edge_y + 1):
                band = int((y - apex[1]) // 5)
                k = 1.1 - 0.4 * t
                colour = roof[0] if t < 0.35 else roof[1] if t < 0.7 else roof[2]
                if (y - apex[1]) % 5 == 4:
                    colour = shade(roof[2], 0.85)
                elif (x + band * 3) % 7 == 0:
                    colour = shade(colour, 0.9)
                c.put(x, y, shade(colour, min(k, 1.05)))
        c.fill("line", (apex[0], apex[1], apex[0], apex[1] - 9), C("5a4a3a"))
        c.fill("ellipse", (apex[0] - 2, apex[1] - 12, apex[0] + 2, apex[1] - 8), C("e8c060"))

    if spec.get("lean"):
        # A woodshed against the east side, stacked with logs under a slope.
        lx = x1 + d - 4
        ly = GROUND - back(d - 4)
        lw = 26
        planks(c, lx, lx + lw, ly - 30, ly, ramp("9a7048", "7a5434", "56381e"), seed)
        c.fill("rect", (lx + 3, ly - 24, lx + lw - 3, ly - 2), C("2e2016"))
        for row in range(3):
            for k in range(4):
                cx, cy = lx + 6 + k * 5 + (row % 2) * 2, ly - 6 - row * 6
                c.fill("ellipse", (cx - 2, cy - 2, cx + 2, cy + 2), C("b8946a"))
                c.put(cx, cy, C("8a6a44"))
        plane(c, (lx - 3, ly - 38), (lx + lw + 4, ly - 30), 10, tiles_tex(roof, True, seed + 5, kind))

    # The east side, laid flat and then onto its slant.
    sh = GROUND - wall_top
    side = Face(d, sh)
    timber_face(side, d, sh, plaster, BEAM, spec["storeys"], storey, footing_h, stone, seed + 1, braces=False)
    for floor in range(spec["storeys"]):
        wy = sh - footing_h - storey * (floor + 1) + 12
        window(side, d // 2 - 8, wy, 14, 17, shutters=shutters if floor == 0 else None, box=box if floor == 0 else None, curtains=curtains, lintel=BEAM)
    paste_side(c, x1 + 1, wall_top, side)

    # The front: the framed wall over the footing.
    front = Face(fw, sh)
    timber_face(front, fw, sh, plaster, BEAM, spec["storeys"], storey, footing_h, stone, seed)
    for (u, v) in front.filled:
        c.put(x0 + u, wall_top + v, front.img.getpixel((u, v)))

    # The roof: two slopes from the ridge, a chimney on the east one, the
    # gable end with its bargeboards in front.
    pitch = fw // 2 + 12
    peak = wall_top - pitch
    over = 5
    eave = wall_top + 5
    left_eave = (x0 - over, eave)
    right_eave = (x1 + over, eave)
    plane(c, (mid, peak), left_eave, d + 4, tiles_tex(roof, True, seed, kind))
    plane(c, (mid, peak), right_eave, d + 4, tiles_tex(roof, False, seed + 1, kind))
    # The ridge: a row of capping, lit along its top.
    for u in range(d + 5):
        c.put(mid + u, peak - back(u) - 1, shade(roof[0], 1.15))
        c.put(mid + u, peak - back(u), shade(roof[2], 0.7))
        c.put(mid + u + 1, peak - back(u), shade(roof[1], 0.8))
    chimney_at = None
    if spec.get("chimney"):
        uc = round(d * 0.5)
        ax, ay = mid, peak
        bx, by = right_eave
        length = math.hypot(bx - ax, by - ay)
        ex, ey = (bx - ax) / length, (by - ay) / length

        def foot(x):
            s = (x - ax - uc) / ex
            return round(ay + ey * s - uc / 2)
        chimney_at = box_chimney(c, mid + uc + 3, foot, 26, stone, ember=spec.get("ember", False))
    # The gable end, plaster and timber.
    tri = Face(W, H)
    tri.fill("poly", [(x0, wall_top), (mid, peak + 4), (x1, wall_top)], plaster[1])
    rr = random.Random(seed + 9)
    for (x, y) in list(tri.filled):
        if rr.random() < 0.07:
            tri.put(x, y, plaster[2] if rr.random() < 0.5 else plaster[0])
    for (x, y) in tri.filled:
        c.put(x, y, tri.img.getpixel((x, y)))
    c.fill("rect", (x0, wall_top - 2, x1, wall_top + 1), BEAM)
    c.fill("rect", (x0, wall_top - 2, x1, wall_top - 2), shade(BEAM, 1.25))
    c.fill("rect", (mid - 1, peak + 6, mid + 1, wall_top), BEAM)
    q = (wall_top - peak) // 2
    c.fill("line", (mid - 2, wall_top - 4, mid - q + 6, peak + q + 2), BEAM, 2)
    c.fill("line", (mid + 2, wall_top - 4, mid + q - 6, peak + q + 2), BEAM, 2)
    if spec.get("dormer") or spec["storeys"] == 2:
        window(c, mid - 6, wall_top - 26, 12, 14, arched=bool(spec.get("dormer")), curtains=curtains, sill=C("6a5a4a"))
    else:
        c.fill("ellipse", (mid - 5, wall_top - 20, mid + 5, wall_top - 10), BEAM)
        c.fill("ellipse", (mid - 3, wall_top - 18, mid + 3, wall_top - 12), C("f0c870"))
        c.fill("rect", (mid, wall_top - 18, mid, wall_top - 12), BEAM)
    # Bargeboards over the gable's edges, carved at the foot.
    for (a, b) in (((x0 - over - 1, eave + 1), (mid, peak - 1)), ((mid, peak - 1), (x1 + over + 1, eave + 1))):
        c.fill("line", (a[0], a[1] + 1, b[0], b[1] + 1), shade(roof[2], 0.55), 4)
        c.fill("line", (a[0], a[1] - 1, b[0], b[1] - 1), C("6a4a30"), 2)
        c.fill("line", (a[0], a[1] - 1, b[0], b[1] - 1), C("8a6440"), 1)
    for x in (x0 - over - 2, x1 + over - 1):
        c.fill("rect", (x, eave, x + 3, eave + 4), C("5a3e28"))
    c.fill("rect", (mid - 1, peak - 6, mid + 1, peak - 1), C("6a4a30"))
    c.put(mid, peak - 7, C("e8c060"))
    if chimney_at:
        CHIMNEYS[(0, seed)] = chimney_at

    # Door, windows and the rest on the front.
    floor_y = GROUND - footing_h
    if spec.get("sign") or fw < 84:
        door_cx = door(c, x0 + 10, floor_y, 20, 36, round_top=spec["roof"] != "thatch", step=stone[1])
        window(c, x1 - 26, floor_y - 30, 16, 18, shutters=shutters, box=box, curtains=curtains, lintel=BEAM)
    else:
        door_cx = door(c, mid - 10, floor_y, 20, 36, round_top=spec["roof"] != "thatch", step=stone[1])
        for wx in (x0 + 10, x1 - 24):
            window(c, wx, floor_y - 30, 14, 18, box=box, curtains=curtains, lintel=BEAM)
    if spec["storeys"] == 2:
        wy = floor_y - storey - 30
        spots = (x0 + 12, x1 - 26) if fw >= 84 else (mid - 7,)
        if fw >= 100:
            spots = (x0 + 12, mid - 7, x1 - 26)
        for wx in spots:
            window(c, wx, wy, 14, 18, box=box if wx != mid - 7 else None, curtains=curtains, lintel=BEAM)
    if spec.get("porch"):
        px0, px1 = door_cx - 18, door_cx + 18
        py = floor_y - 46
        for px in (px0 + 1, px1 - 3):
            c.fill("rect", (px, py + 4, px + 2, floor_y), C("6a4a30"))
            c.fill("rect", (px, py + 4, px, floor_y), C("8a6440"))
        plane(c, (px0 - 3, py), (px1 + 3, py), 9, tiles_tex(roof, True, seed + 7, kind))
        c.fill("rect", (px0 - 3, py + 1, px1 + 3, py + 4), shade(roof[2], 0.7))
        c.fill("rect", (px0 - 3, py + 1, px1 + 3, py + 1), roof[1])
    if spec.get("sign"):
        sx = x1 + 3
        sy = floor_y - 52
        c.fill("rect", (sx, sy, sx + 18, sy + 1), C("2e2420"))
        c.fill("line", (sx, sy + 8, sx + 8, sy + 1), C("2e2420"))
        for k in (sx + 5, sx + 15):
            c.fill("rect", (k, sy + 2, k, sy + 5), C("2e2420"))
        c.fill("rect", (sx + 3, sy + 6, sx + 18, sy + 19), C("b89060"))
        c.fill("rect", (sx + 3, sy + 6, sx + 18, sy + 6), C("d8b080"))
        c.fill("rect", (sx + 3, sy + 19, sx + 18, sy + 19), C("6e5434"))
        c.fill("rect", (sx + 18, sy + 6, sx + 18, sy + 19), C("6e5434"))
        mark = spec["sign"]
        if mark == "inn":
            c.fill("rect", (sx + 7, sy + 9, sx + 13, sy + 15), C("e8c060"))
            c.fill("rect", (sx + 14, sy + 10, sx + 15, sy + 13), C("e8c060"))
            c.fill("rect", (sx + 7, sy + 9, sx + 13, sy + 10), C("fff8e0"))
        elif mark == "smith":
            c.fill("rect", (sx + 6, sy + 10, sx + 15, sy + 12), C("9aa4b0"))
            c.fill("rect", (sx + 9, sy + 13, sx + 12, sy + 16), C("7a8490"))
            c.fill("rect", (sx + 6, sy + 10, sx + 15, sy + 10), C("d0d8e0"))
        else:
            c.fill("ellipse", (sx + 6, sy + 9, sx + 15, sy + 16), C("e0a860"))
            c.fill("line", (sx + 8, sy + 11, sx + 13, sy + 11), C("f8d8a0"))
    if spec.get("vines"):
        vines(c, x0 + 2, x1 - 2, wall_top + 4, floor_y, seed, 5)
    c.outline()
    DOORS[(0, seed)] = door_cx
    FOOTPRINTS[(0, seed)] = (x0, x0 + w, d)
    return c


# ------------------------------------------------------------------ elves
ELF_ROOFS = [
    [C("a8d898"), C("7cbc7a"), C("5a9a62"), C("3e7450"), C("2a5440")],
    [C("9ad8d0"), C("68bab4"), C("4a9894"), C("327472"), C("225656")],
    [C("dce4ec"), C("b4c0d0"), C("8e9cb0"), C("6a7890"), C("4c5870")],
    [C("f0c870"), C("d8a448"), C("b47e30"), C("8a5a22"), C("64401a")],
    [C("c4dc84"), C("98bc5a"), C("74983e"), C("52722c"), C("3a5220")],
]
ELF = [dict(form=f, roof=r, w=w) for f, r, w in [
    ("hall", 0, 136), ("dome", 1, 112), ("spire", 2, 100), ("tiers", 0, 132), ("roots", 4, 118),
    ("hall", 3, 148), ("dome", 2, 104), ("spire", 1, 94), ("tiers", 4, 140), ("roots", 0, 110),
    ("crescent", 1, 144), ("hall", 2, 128), ("spire", 3, 104), ("dome", 4, 120), ("crescent", 0, 136)]]
BIRCH = ramp("f6f2e8", "e0dace", "b4ae9e")
LIVING = ramp("b0926a", "86684a", "5a4430")
ELF_GLASS = (C("e4fff8"), C("b8f0e8"), C("80c8c4"))
ELF_LIGHT = C("c8fff0")


def leaf(colours, s, col, seed, lit):
    """The colour of the roof at `s` pixels above the eave and `col` along
    it: rounded leaf scales in staggered rows, each lit on its upper left,
    darker along its rim, with its own tint; the gaps between in shadow,
    and now and then a tiny flower growing on the roof."""
    row = int(s // 5)
    f = s - row * 5                    # 0 at a scale's rounded foot
    off = 3.5 if row % 2 else 0.0
    g = (col + off) % 7
    index = int((col + off) // 7)
    dx = g - 3.0
    t = _h(seed, row, index)
    base = 1 if lit else 2
    if t < 0.15:
        base += 1
    elif t > 0.85:
        base -= 1
    base = max(0, min(base, 3))
    # The rounded foot of the scale; above it the scale is full width and
    # tucks under the row above.
    if f < 3:
        inside = dx * dx / 12.25 + (3 - f) ** 2 / 9.0 <= 1.0
        rim = dx * dx / 12.25 + (3 - f) ** 2 / 9.0 > 0.55
    else:
        inside = abs(dx) <= 3.4
        rim = abs(dx) > 2.6
    if not inside:
        return colours[4] if not lit else colours[3]
    if lit and 0.97 < t and abs(dx) < 0.6 and 2 < f < 3:
        return C("f4e8f0") if index % 2 else C("f8e070")
    if rim:
        return colours[min(base + 1, 4)]
    if dx < 0 and 1.5 < f < 4:
        return colours[max(base - 1, 0)]
    return colours[base]


def elf_roof(c, x0, x1, base, height, d, colours, seed, ridge=0.3, sag=4, lift=0, curl=8, finial=True, hang=True):
    """A sweeping elven roof over a body x0..x1 wide and `d` deep. Its
    ridge runs across and sags gently between ends that lift (one end may
    lift far higher, curling up like a leaf); the hips sweep down to wide,
    deep eaves whose corners turn up into hooks of living wood hung with
    lanterns. Laid in rows of leaf scales that follow the eaves: the front
    face in the light, the east in shade, a sliver of the west lit bright.
    Gilded trim along the hips, and a finial with a glowing seed."""
    over = 12
    fl = (x0 - over, base)
    fr = (x1 + over, base)
    br = (x1 + over + d, base - back(d))
    bl = (x0 - over + d, base - back(d))
    top = base - back(d) // 2 - height
    centre = (x0 + x1 + d) / 2
    half = (fr[0] - fl[0]) * ridge / 2
    r1 = (centre - half, top - lift)
    r2 = (centre + half, top)
    span = fr[0] - fl[0]

    def front_eave(x):
        t = (x - fl[0]) / span
        return base - curl * abs(2 * t - 1) ** 4

    def east_eave(x):
        t = (x - fr[0]) / max(br[0] - fr[0], 1)
        return fr[1] - (x - fr[0]) / 2 - curl * (t ** 4 + (1 - t) ** 4) * 0.9

    def west_eave(x):
        t = (x - fl[0]) / max(bl[0] - fl[0], 1)
        return fl[1] - (x - fl[0]) / 2 - curl * (t ** 4 + (1 - t) ** 4) * 0.9

    def hip(a, b, n=70):
        # From an eave corner up to a ridge end: low and flat at first,
        # sweeping up steeply at the last.
        pts = []
        for k in range(n + 1):
            t = k / n
            x = a[0] + (b[0] - a[0]) * t
            y = a[1] - curl + (b[1] - a[1] + curl) * (t ** 1.9)
            pts.append((x, y))
        return pts

    def ridge_line(n=40):
        pts = []
        for k in range(n + 1):
            t = k / n
            x = r1[0] + (r2[0] - r1[0]) * t
            y = r1[1] + (r2[1] - r1[1]) * t + sag * math.sin(math.pi * t)
            pts.append((x, y))
        return pts

    h_fl, h_fr, h_br, h_bl = hip(fl, r1), hip(fr, r2), hip(br, r2), hip(bl, r1)
    rl = ridge_line()
    faces = (
        ("west", h_fl + h_bl[::-1], west_eave, fl[0], 1.12),
        ("east", h_fr + h_br[::-1] + [(br[0], br[1] + 1), (fr[0], fr[1] + 1)], east_eave, fr[0], 0.0),
        ("front", h_fl + rl + h_fr[::-1] + [(fr[0], base + 1), (fl[0], base + 1)], front_eave, fl[0], 1.0),
    )
    for name, poly, eave, origin, _ in faces:
        mask = Face(W, H)
        mask.fill("poly", poly, (1, 1, 1, 255))
        lit = name != "east"
        for (x, y) in mask.filled:
            e = eave(x)
            if y > e + 0.5:
                continue
            colour = leaf(colours, e - y, x - origin, seed + (0 if name == "front" else 7 if name == "east" else 13), lit)
            if name == "west":
                colour = shade(colour, 1.08)
            c.put(x, y, colour)
        if name == "west":
            continue
        # The eave: a beam of living wood under the scales, studded with gold.
        x_from, x_to = (fl[0], fr[0]) if name == "front" else (fr[0], br[0])
        for x in range(round(x_from), round(x_to) + 1):
            e = round(eave(x))
            for k, tone in ((1, LIVING[0] if lit else LIVING[1]), (2, LIVING[1] if lit else LIVING[2]), (3, LIVING[1] if lit else LIVING[2]), (4, LIVING[2])):
                c.put(x, e + k, tone)
            c.put(x, e + 5, shade(LIVING[2], 0.7))
            if x % 8 == 0:
                c.put(x, e + 2, C("e8c060"))
                c.put(x, e + 3, C("b89040"))
    # Gilded trim along the hips and the ridge.
    for pts, tone in ((h_fl, C("f0dc90")), (h_fr, C("e8d080")), (rl, C("f4e4a0")), (h_br, C("b8a060"))):
        for (x, y) in pts[2:]:
            c.put(round(x), round(y), tone)
            c.put(round(x), round(y) + 1, shade(tone, 0.7))
    # The corners turn up into hooks that curl back on themselves.
    hook = ((0, 0), (1, -1), (2, -2), (3, -4), (3, -6), (2, -7), (1, -8), (0, -8), (-1, -7), (-1, -6), (0, -5))
    for (x, y), way in ((fl, -1), (fr, 1), (br, 1)):
        ty = round(y - curl + 2)
        for k, (dx, dy) in enumerate(hook):
            c.put(x + way * dx, ty + dy, LIVING[0] if k < 6 else LIVING[1])
            c.put(x + way * dx + way, ty + dy, LIVING[1] if k < 6 else LIVING[2])
        c.put(x + way * 1, ty - 6, C("e8c060"))
        if hang:
            lantern(c, x, ty + 6, ELF_LIGHT, chain=5)
    # Ends of a lifted ridge curl over too.
    if lift:
        for k, (dx, dy) in enumerate(hook):
            c.put(round(r1[0]) - dx, round(r1[1]) + dy, LIVING[0] if k < 6 else LIVING[1])
    if finial:
        ax, ay = round((r1[0] + r2[0]) / 2) if not lift else round(r2[0]), round(min(r1[1], r2[1]) if not lift else r2[1])
        if not lift:
            ay = round(r1[1] + sag)
        c.fill("rect", (ax, ay - 18, ax + 1, ay), C("d8c890"))
        for dy, w in ((-6, 3), (-11, 2)):
            c.fill("rect", (ax - w, ay + dy, ax + 1 + w, ay + dy), C("c8b070"))
        c.fill("ellipse", (ax - 3, ay - 26, ax + 4, ay - 19), C("80e8d8"))
        c.fill("ellipse", (ax - 1, ay - 25, ax + 1, ay - 23), C("e8fff8"))
        for way in (-1, 1):
            for k in range(7):
                c.put(ax + (1 if way > 0 else 0) + way * (1 + k), ay - 3 - (k * k) // 8, C("98d088") if k < 5 else C("5a9a62"))
    return r1, r2


def elf_house(spec, seed):
    """An elven house of pale birch and living wood."""
    c = Face(W, H)
    w = spec["w"]
    form = spec["form"]
    roof = ELF_ROOFS[spec["roof"]]
    d = round(w * 0.34)
    fw = w - d
    x0 = 128 - w // 2
    x1 = x0 + fw - 1
    mid = (x0 + x1) // 2
    c.shadow(128 + d // 3, GROUND - back(d) // 2, w // 2 + 10, back(d) // 2 + 6, 70)
    base = GROUND
    if form == "roots":
        # Up on its own roots: a twisting trunk, roots splaying into the
        # ground, a little stair of boards up to the door.
        base = GROUND - 42
        tx = (x0 + x1 + d) // 2 - 9
        for x in range(tx, tx + 18):
            for y in range(base - back(d) // 2, GROUND - 2):
                twist = (x - tx + (y // 5)) % 9
                c.put(x, y, LIVING[0] if twist < 3 else LIVING[1] if twist < 7 else LIVING[2])
        for dx, dy, wid in ((-34, 0, 4), (-20, 2, 4), (20, 1, 4), (32, -4, 3), (8, -8, 3), (-8, -6, 3)):
            c.fill("line", (tx + 9, base + 14, tx + 9 + dx, GROUND - 2 + dy), LIVING[1], wid)
            c.fill("line", (tx + 9, base + 14, tx + 9 + dx, GROUND - 3 + dy), LIVING[0], 1)
        for k in range(6):
            sx, sy = mid - 20 - k * 4, base + 4 + k * 7
            c.fill("rect", (sx, sy, sx + 14, sy + 2), LIVING[1])
            c.fill("rect", (sx, sy, sx + 14, sy), LIVING[0])
        c.fill("line", (mid - 20, base + 2, mid - 42, GROUND - 2), LIVING[2], 2)
    if form == "dome":
        door_cx = _elf_dome(c, w, roof, seed, base)
        c.outline()
        DOORS[(1, seed)] = door_cx
        FOOTPRINTS[(1, seed)] = (128 - w // 2 + 6, 128 + w // 2 - 6, 24)
        return c

    tall = form == "spire"
    wall_top = base - (48 if not tall else 76)
    wall_h = base - wall_top
    # The east side, birch boards with an arched window and its corner post.
    side = Face(d, wall_h)
    planks(side, 0, d - 1, 0, wall_h - 1, BIRCH, seed + 1, width=6)
    window(side, d // 2 - 7, wall_h - 38, 13, 24, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    if tall:
        window(side, d // 2 - 6, 10, 11, 20, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    for x in (d - 4, d - 3, d - 2, d - 1):
        side.fill("rect", (x, 0, x, wall_h - 1), LIVING[0] if x == d - 4 else LIVING[1] if x < d - 1 else LIVING[2])
    paste_side(c, x1 + 1, wall_top, side)
    # The front.
    planks(c, x0, x1, wall_top, base - 1, BIRCH, seed, width=6)
    c.fill("rect", (x0, base - 4, x1, base - 1), LIVING[2])
    c.fill("rect", (x0, base - 4, x1, base - 4), LIVING[1])
    # Living posts twisting up the corners and branching into the eaves.
    for x, lean in ((x0, -1), (x1 - 3, 1)):
        for y in range(wall_top - 4, base):
            k = (y // 4) % 3
            c.fill("rect", (x, y, x + 3, y), LIVING[1])
            c.put(x + k, y, LIVING[0])
            c.put(x + 3, y, LIVING[2])
        c.fill("line", (x + 1, wall_top + 2, x + 1 + lean * 9, wall_top - 8), LIVING[1], 2)
        c.fill("line", (x + 1 + lean * 9, wall_top - 8, x + 1 + lean * 12, wall_top - 7), LIVING[0], 1)
    if form == "tiers":
        elf_roof(c, x0, x1, wall_top + 3, 22, d, roof, seed, ridge=0.45, sag=2, curl=7, finial=False)
        # The upper tier on a short drum of birch.
        ux0, ux1 = x0 + 22, x1 - 22
        drum_top = wall_top - 34
        side2 = Face(d - 10, 24)
        planks(side2, 0, d - 11, 0, 23, BIRCH, seed + 4, width=6)
        paste_side(c, ux1 + 1, drum_top + back(5) + 4, side2)
        planks(c, ux0, ux1, drum_top + 4, drum_top + 27, BIRCH, seed + 3, width=6)
        for wx in range(ux0 + 6, ux1 - 8, 14):
            window(c, wx, drum_top + 9, 7, 12, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=False)
        elf_roof(c, ux0, ux1, drum_top + 6, 40, d - 10, roof, seed + 2, ridge=0.15, curl=7, hang=False)
    elif form == "crescent":
        elf_roof(c, x0, x1, wall_top + 3, 40, d, roof, seed, ridge=0.55, sag=10, lift=34, curl=12)
    else:
        elf_roof(c, x0, x1, wall_top + 3, 96 if tall else 54, d, roof, seed, ridge=0.0 if tall else 0.32, sag=0 if tall else 5, curl=12 if tall else 10)
    # A round door of living wood under an arch of leaves, arched windows.
    door_cx = door(c, mid - 10, base - 3, 20, 36, wood=ramp("a07a50", "7a5a3a", "54402a"), round_top=True, surround=LIVING[1], step=LIVING[0])
    for k in range(14):
        a = math.pi * k / 13
        c.put(round(door_cx + math.cos(a) * 14), round(base - 3 - 26 - math.sin(a) * 14) + 6, C("6aa850") if k % 2 else C("98d078"))
    if fw >= 84:
        for wx in (x0 + 10, x1 - 22):
            window(c, wx, base - 34, 13, 24, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    else:
        window(c, x0 + 8, base - 34, 11, 22, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    if tall:
        window(c, mid - 7, wall_top + 8, 13, 22, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    vines(c, x0 + 3, x1 - 3, wall_top + 2, base - 4, seed, 5)
    c.outline()
    DOORS[(1, seed)] = door_cx
    FOOTPRINTS[(1, seed)] = (x0, x0 + w, d) if form != "roots" else (mid - 24, mid + d + 12, d)
    return c


def _elf_dome(c, w, roof, seed, base):
    """A round house: birch walls curving away, a dome of leaf shingles in
    rings, ribs of living wood rising to a finial."""
    cx = 128
    rx = w // 2 - 6
    ry = rx // 3
    wall_top = base - 40
    # Walls: a drum, lit on the left, boards curving round.
    for x in range(cx - rx, cx + rx + 1):
        t = (x - cx) / rx
        bottom = base - ry + round(ry * math.sqrt(max(0.0, 1 - t * t)))
        light = 1.06 - 0.32 * (t + 1) / 2
        board = int((math.asin(max(-1.0, min(1.0, t))) + 2) * 14) % 2
        tone = BIRCH[1] if board else BIRCH[0]
        for y in range(wall_top - ry, bottom + 1):
            c.put(x, y, shade(tone, light) if abs(t) < 0.97 else shade(BIRCH[2], light))
        for k in range(3):
            c.put(x, bottom - k, shade(LIVING[2 if k < 2 else 1], light))
    # The dome: rings of leaves, wider at the foot.
    top = wall_top - ry - rx + 4
    for y in range(top, wall_top + 3):
        v = (y - top) / (wall_top + 2 - top)
        half = (rx + 6) * math.sin(math.acos(max(-1.0, 1 - v)))
        for x in range(round(cx - half), round(cx + half) + 1):
            t = (x - cx) / max(half, 1)
            lit = t < 0.25
            s = (wall_top + 2 - y) * 1.0 + (1 - math.sqrt(max(0.0, 1 - t * t))) * 8
            colour = leaf(roof, s, (x - cx) * (1.4 - v * 0.6) + 200, seed, lit)
            if t > 0.65:
                colour = shade(colour, 0.9)
            c.put(x, y, colour)
    # Ribs of living wood up the dome.
    for k in (-0.62, -0.2, 0.2, 0.62):
        for y in range(top + 2, wall_top + 2):
            v = (y - top) / (wall_top + 2 - top)
            half = (rx + 6) * math.sin(math.acos(max(-1.0, 1 - v)))
            c.put(round(cx + k * half), y, LIVING[1] if k < 0 else LIVING[2])
    for x in range(cx - rx - 6, cx + rx + 7):
        c.put(x, wall_top + 3, LIVING[1])
        c.put(x, wall_top + 4, LIVING[2])
    c.fill("rect", (cx, top - 16, cx + 1, top), C("d8c890"))
    c.fill("ellipse", (cx - 3, top - 24, cx + 4, top - 17), C("80e8d8"))
    c.fill("ellipse", (cx - 1, top - 23, cx + 1, top - 21), C("e8fff8"))
    door_cx = door(c, cx - 14, base - 3, 20, 34, wood=ramp("a07a50", "7a5a3a", "54402a"), round_top=True, surround=LIVING[1], step=LIVING[0])
    for wx in (cx - rx + 8, cx + 14):
        window(c, wx, base - 34, 12, 22, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=LIVING[1])
    vines(c, cx - rx + 4, cx + rx - 4, wall_top - ry + 2, base - 6, seed, 5)
    lantern(c, cx - rx - 4, wall_top + 10, ELF_LIGHT)
    lantern(c, cx + rx + 4, wall_top + 10, ELF_LIGHT)
    return door_cx


# ------------------------------------------------------------------ dwarves
DWARF_STONES = [ramp("b0aca8", "8a8682", "5e5a56"), ramp("c0a890", "9c8670", "6e5c4a"), ramp("c08c70", "9a6a52", "6c4636"),
                ramp("a2a2b0", "7c7c8a", "52525e")]
DWARF = [dict(form=f, stone=s, w=w) for f, s, w in [
    ("hall", 0, 156), ("hill", 1, 140), ("forge", 2, 150), ("tower", 3, 96), ("hall", 1, 136),
    ("turf", 0, 140), ("hill", 2, 128), ("forge", 0, 160), ("tower", 1, 104), ("turf", 3, 146),
    ("hall", 2, 164), ("hill", 3, 132), ("forge", 1, 140), ("turf", 2, 126), ("tower", 0, 108)]]
SLATE = ramp("767a88", "565a68", "3a3e4a")
TURF = ramp("94ba62", "6e9448", "4a7032")
WARM = (C("ffd890"), C("ffb860"), C("e08838"))


def quoins(c, x, y0, y1, stone, wide=7):
    for y in range(y0, y1, 9):
        w = wide if (y // 9) % 2 else wide - 3
        c.fill("rect", (x, y, x + w, min(y + 7, y1)), stone[0])
        c.fill("rect", (x, y, x + w, y), shade(stone[0], 1.12))
        c.fill("rect", (x, min(y + 7, y1), x + w, min(y + 7, y1)), shade(stone[2], 0.75))


def hip_roof(c, x0, x1, base, height, d, colours, kind, seed):
    """A low hipped roof, its ridge running across: the front slope, the
    east hip in shade, a sliver of the west hip in the light."""
    over = 5
    fl, fr = (x0 - over, base), (x1 + over, base)
    br, bl = (x1 + over + d, base - back(d)), (x0 - over + d, base - back(d))
    inset = max(d // 2 + 4, 10)
    ridge_y = base - back(d) // 2 - height
    r1 = (x0 - over + d // 2 + inset, ridge_y)
    r2 = (x1 + over + d // 2 - inset, ridge_y)
    r = random.Random(seed)
    for pts, name in (([fl, r1, bl], "west"), ([fr, r2, br], "east"), ([fl, r1, r2, fr], "front")):
        mask = Face(W, H)
        mask.fill("poly", pts, (1, 1, 1, 255))
        lit = {"west": 1.08, "front": 1.0, "east": 0.78}[name]
        for (x, y) in mask.filled:
            if name == "east":
                s = (fr[1] - (x - fr[0]) / 2) - y
            else:
                s = base - y
            if kind == "turf":
                n = _h(seed, x // 2, int(s) // 2)
                colour = colours[0] if n < 0.35 else colours[1] if n < 0.8 else colours[2]
                if n > 0.97:
                    colour = C("f0e070") if (x + y) % 2 else C("f4f0f0")
            else:
                row = int(s // 5)
                g = (x + row * 4) % 9
                colour = colours[1] if (s % 5) > 1.2 else colours[0]
                if (s % 5) < 0.8:
                    colour = shade(colours[2], 0.85)
                if g == 0:
                    colour = shade(colours[2], 0.9)
                colour = shade(colour, 1 + (_h(seed, row, (x + row * 4) // 9) - 0.5) * 0.12)
            c.put(x, y, shade(colour, lit))
    if kind == "turf":
        # Earth and roots showing under the turf along the eaves, tufts on top.
        for x in range(fl[0], fr[0] + 1):
            c.put(x, base + 1, C("6a4a30"))
            c.put(x, base + 2, C("4a3420"))
            if x % 5 == 0:
                c.put(x, base + 3, C("4a3420"))
        for x in range(fr[0], br[0] + 1):
            y = fr[1] - (x - fr[0]) // 2
            c.put(x, y + 1, C("5a3e28"))
            c.put(x, y + 2, C("3e2c1c"))
        for x in range(r1[0] - 4, r2[0] + 5, 2):
            c.put(x, ridge_y - 1, C("b4d878"))
            if r.random() < 0.5:
                c.put(x, ridge_y - 2, C("c8e890"))
            if r.random() < 0.12:
                c.put(x + 1, ridge_y - 3, C("f0e070"))
    else:
        c.fill("line", (fl[0], fl[1] + 1, fr[0], fr[1] + 1), shade(colours[2], 0.6), 2)
        c.fill("line", (fr[0], fr[1] + 1, br[0], br[1] + 1), shade(colours[2], 0.5), 2)
        c.fill("line", (r1[0], ridge_y, r2[0], ridge_y), shade(colours[0], 1.2), 1)
        c.fill("line", (r1[0], ridge_y + 1, r2[0], ridge_y + 1), shade(colours[2], 0.8), 1)
        c.fill("line", (fr[0], fr[1], r2[0], r2[1]), shade(colours[0], 1.1), 1)
        c.fill("line", (fl[0], fl[1], r1[0], r1[1]), shade(colours[0], 1.15), 1)
    return r1, r2


def dwarf_house(spec, seed):
    """A dwarven house of dressed stone."""
    c = Face(W, H)
    w = spec["w"]
    stone = DWARF_STONES[spec["stone"]]
    form = spec["form"]
    if form == "hill":
        _dwarf_hill(c, spec, seed, stone)
        c.outline()
        return c
    d = round(w * 0.36) if form != "tower" else 36
    fw = w - d
    x0 = 128 - w // 2
    x1 = x0 + fw - 1
    mid = (x0 + x1) // 2
    height = 62 if form != "tower" else 124
    top = GROUND - height
    c.shadow(128 + d // 3, GROUND - back(d) // 2, w // 2 + 10, back(d) // 2 + 6, 70)
    # The east wall, laid flat with its windows, then onto its slant.
    side = Face(d, height)
    blocks(side, 0, d - 1, 0, height - 1, stone, seed + 1)
    quoins(side, d - 7, 0, height - 1, stone)
    window(side, d // 2 - 8, height - 40, 12, 14, frame=IRON, glass=WARM, sill=stone[0], lintel=shade(stone[2], 0.8))
    if form == "tower":
        window(side, d // 2 - 8, 26, 12, 14, frame=IRON, glass=WARM, sill=stone[0], lintel=shade(stone[2], 0.8))
    paste_side(c, x1 + 1, top, side)
    blocks(c, x0, x1, top, GROUND - 1, stone, seed)
    quoins(c, x0, top, GROUND - 1, stone)
    quoins(c, x1 - 6, top, GROUND - 1, stone)
    # A plinth of bigger blocks along the foot.
    c.fill("rect", (x0 - 1, GROUND - 7, x1 + 1, GROUND - 1), shade(stone[1], 0.9))
    c.fill("rect", (x0 - 1, GROUND - 7, x1 + 1, GROUND - 7), shade(stone[0], 1.1))
    chimney_at = None
    if form == "tower":
        # A flat roof walked behind battlements on the front and east, a
        # hatch, and a banner pole.
        for u in range(d):
            for x in range(x0, x1 + 1):
                y = top - back(u)
                plank = (u // 4) % 2
                c.put(x + u, y, shade(C("8a6a4a") if plank else C("7a5c40"), 1.0 - u * 0.004))
        c.fill("rect", (x0 + 16, top - 14, x0 + 28, top - 9), C("4a3424"))
        for x in range(x0 - 2, x1 + 2, 9):
            c.fill("rect", (x, top - 10, x + 5, top), stone[0])
            c.fill("rect", (x + 5, top - 10, x + 5, top), stone[1])
            c.fill("rect", (x, top - 10, x + 5, top - 10), shade(stone[0], 1.12))
        c.fill("rect", (x0 - 2, top - 2, x1 + 2, top + 2), stone[1])
        c.fill("rect", (x0 - 2, top - 2, x1 + 2, top - 2), shade(stone[0], 1.12))
        for u in range(0, d, 8):
            yy = top - back(u)
            c.fill("rect", (x1 + u, yy - 10, x1 + u + 3, yy), shade(stone[1], 0.85))
            c.fill("rect", (x1 + u + 4, yy - 12, x1 + u + 4, yy - 1), shade(stone[2], 0.8))
        px = x0 + fw // 2 + d // 2
        py = top - back(d) // 2
        c.fill("rect", (px, py - 34, px + 1, py), C("5a4a3a"))
        c.fill("poly", [(px + 2, py - 34), (px + 20, py - 30), (px + 2, py - 22)], C("b8443a"))
        c.fill("line", (px + 2, py - 33, px + 14, py - 30), C("d86a5a"))
        c.put(px + 7, py - 29, C("e8c060"))
    elif form == "turf":
        hip_roof(c, x0, x1, top + 3, 20, d, TURF, "turf", seed)
    else:
        r1, r2 = hip_roof(c, x0, x1, top + 3, 20, d, SLATE, "slate", seed)
        if form == "forge":
            ridge = r2[1]
            chimney_at = box_chimney(c, r2[0] - 16, lambda x: ridge + 14, 40, stone, ember=True, deep=8, width=14)
    if chimney_at:
        CHIMNEYS[(2, seed)] = chimney_at
    floor_y = GROUND - 7
    if form == "forge":
        # The forge mouth glowing on the front, an anvil before it.
        fx = x0 + 12
        c.fill("rect", (fx - 3, floor_y - 30, fx + 24, floor_y - 27), shade(stone[2], 0.6))
        c.fill("ellipse", (fx, floor_y - 26, fx + 21, floor_y - 6), C("2a1a14"))
        c.fill("rect", (fx, floor_y - 16, fx + 21, floor_y), C("2a1a14"))
        for y in range(floor_y - 14, floor_y):
            for x in range(fx + 3, fx + 19):
                t = (y - (floor_y - 14)) / 14
                c.lit(x, y, C("ffd060") if t > 0.7 and (x + y) % 3 else C("ff8a30") if t > 0.35 else C("c04a20"))
        c.fill("rect", (fx + 4, floor_y + 1, fx + 18, floor_y + 4), C("4a4e56"))
        c.fill("rect", (fx + 8, floor_y - 3, fx + 14, floor_y), C("5a5e66"))
        c.fill("rect", (fx + 2, floor_y - 6, fx + 20, floor_y - 3), C("6a6e76"))
        c.fill("rect", (fx + 2, floor_y - 6, fx + 20, floor_y - 6), C("a8b0b8"))
    door_x = mid - 12 if form != "forge" else x1 - 34
    door_cx = door(c, door_x, floor_y, 24, 38, wood=ramp("7a5434", "5a3c24", "3a2616"), iron=True, round_top=True, surround=shade(stone[2], 0.9), step=stone[0])
    if form != "forge" and fw >= 86:
        for wx in (x0 + 12, x1 - 26):
            window(c, wx, floor_y - 34, 13, 15, frame=IRON, glass=WARM, sill=stone[0], lintel=shade(stone[2], 0.8))
    if form == "tower":
        window(c, mid - 6, top + 24, 12, 15, frame=IRON, glass=WARM, sill=stone[0], lintel=shade(stone[2], 0.8))
        window(c, mid - 6, top + 56, 12, 15, frame=IRON, glass=WARM, sill=stone[0], lintel=shade(stone[2], 0.8))
    # Carved runes over the door and a shield on the corner.
    for k in range(7):
        rx = door_cx - 12 + k * 4
        c.fill("rect", (rx, floor_y - 48, rx + 1, floor_y - 45), C("e8c060") if k % 2 else shade(stone[2], 0.6))
    bx, by = x1 + 5, floor_y - 54
    c.fill("poly", [(bx, by), (bx + 10, by - 5), (bx + 10, by + 8), (bx + 5, by + 15), (bx, by + 13)], C("9a3428"))
    c.fill("poly", [(bx, by), (bx + 5, by - 2), (bx + 5, by + 14), (bx, by + 13)], C("c04a3a"))
    c.fill("rect", (bx + 3, by + 3, bx + 6, by + 6), C("e8c060"))
    c.outline()
    DOORS[(2, seed)] = door_cx
    FOOTPRINTS[(2, seed)] = (x0, x0 + w, d)
    return c


def _dwarf_hill(c, spec, seed, stone):
    """A hall dug into the hillside: a grassy mound lit from the left, a
    carved stone face with a deep doorway and runes, a chimney poking out
    of the turf."""
    w = spec["w"]
    x0, x1 = 128 - w // 2, 128 + w // 2
    c.shadow(132, GROUND - 4, w // 2 + 14, 9, 70)
    r = random.Random(seed)
    top = GROUND - 92
    for y in range(top, GROUND):
        v = (y - top) / (GROUND - top)
        half = (w // 2 + 10) * math.sqrt(max(0.0, 1 - (1 - v) ** 2))
        cx = 132
        for x in range(round(cx - half), round(cx + half) + 1):
            t = (x - cx) / max(half, 1)
            light = (-t * 0.7 - (1 - v) * 0.8)
            colour = TURF[0] if light > 0.15 else TURF[1] if light > -0.45 else TURF[2]
            n = r.random()
            if n < 0.08:
                colour = shade(colour, 1.1)
            elif n < 0.14:
                colour = shade(colour, 0.88)
            elif n < 0.145:
                colour = C("f0e070")
            c.put(x, y, colour)
    # The stone face cut into it, its east cheek going back.
    fx0, fx1 = 128 - 30, 128 + 30
    ftop = GROUND - 56
    side = Face(10, 56)
    blocks(side, 0, 9, 0, 55, stone, seed + 1)
    paste_side(c, fx1 + 1, ftop, side, 0.7)
    blocks(c, fx0, fx1, ftop, GROUND - 1, stone, seed)
    for x in range(fx0 - 4, fx1 + 5):
        t = (x - (fx0 - 4)) / (fx1 - fx0 + 8)
        y = ftop - round(16 * math.sin(math.pi * t))
        for k in range(6):
            c.put(x, y + k, shade(stone[0] if k < 2 else stone[1], 1.0 - 0.15 * t))
    for k in range(9):
        c.fill("rect", (128 - 17 + k * 4, ftop - 6, 128 - 16 + k * 4, ftop - 3), C("e8c060") if k % 2 else shade(stone[2], 0.6))
    door_cx = door(c, 128 - 13, GROUND - 3, 26, 40, wood=ramp("7a5434", "5a3c24", "3a2616"), iron=True, round_top=True, surround=shade(stone[2], 0.9), step=stone[0])
    for wx in (fx0 + 4, fx1 - 15):
        window(c, wx, GROUND - 36, 11, 13, frame=IRON, glass=WARM, sill=stone[0])
    CHIMNEYS[(2, seed)] = box_chimney(c, x1 - 30, lambda x: top + 26, 24, stone, deep=6, width=11)
    DOORS[(2, seed)] = door_cx
    FOOTPRINTS[(2, seed)] = (x0 + 6, x1 - 6, 30)


# ------------------------------------------------------------------ goblins
HIDES = [ramp("c0a070", "9a7c52", "6e5636"), ramp("948460", "726446", "4e4432"), ramp("aa6a50", "86503c", "5a3426")]
POLE = ramp("9a7a50", "76583a", "523c26")


def hide(c, pts, colours, seed, light=(-0.8, -0.3)):
    """A stretch of hide: shaded, mottled."""
    mask = Face(W, H)
    mask.fill("poly", pts, (1, 1, 1, 255))
    if not mask.filled:
        return
    xs = [p[0] for p in mask.filled]
    ys = [p[1] for p in mask.filled]
    cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
    rx, ry = max((max(xs) - min(xs)) / 2, 1), max((max(ys) - min(ys)) / 2, 1)
    r = random.Random(seed)
    for (x, y) in mask.filled:
        t = (x - cx) / rx * light[0] + (y - cy) / ry * light[1]
        colour = colours[0] if t > 0.3 else colours[2] if t < -0.4 else colours[1]
        if _h(seed, x // 6, y // 5) < 0.12:
            colour = shade(colour, 0.9)
        if r.random() < 0.03:
            colour = shade(colour, 1.1)
        c.put(x, y, colour)


def stitch(c, a, b, colour=C("3a2a1a")):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])))
    for k in range(0, n, 3):
        t = k / max(n, 1)
        x = round(a[0] + (b[0] - a[0]) * t)
        y = round(a[1] + (b[1] - a[1]) * t)
        c.put(x, y, colour)
        c.put(x + 1, y, colour)


def skull(c, x, y):
    c.fill("ellipse", (x - 4, y - 4, x + 4, y + 3), C("e8e0cc"))
    c.fill("rect", (x - 2, y + 3, x + 2, y + 5), C("d0c8b4"))
    c.fill("rect", (x - 3, y - 1, x - 2, y), C("1a1410"))
    c.fill("rect", (x + 2, y - 1, x + 3, y), C("1a1410"))
    c.put(x, y + 2, C("3a3028"))
    c.put(x - 2, y - 3, C("fff8e8"))


def goblin_tent(kind, seed):
    c = Face(W, H)
    g = GROUND
    if kind == "cone":
        c.shadow(130, g - 2, 52, 9, 70)
        apex = (128, g - 112)
        hide(c, [(76, g), apex, (180, g)], HIDES[0], seed)
        for (px, py, pw, ph, h) in ((96, g - 44, 18, 14, 1), (138, g - 66, 16, 12, 2), (150, g - 24, 20, 14, 1), (112, g - 86, 12, 10, 2)):
            hide(c, [(px, py), (px + pw, py + 2), (px + pw - 1, py + ph), (px + 1, py + ph - 1)], HIDES[h], seed + px)
            for (a, b) in (((px, py), (px + pw, py + 2)), ((px + pw, py + 2), (px + pw - 1, py + ph)), ((px + 1, py + ph - 1), (px + pw - 1, py + ph)), ((px, py), (px + 1, py + ph - 1))):
                stitch(c, a, b)
        for k in (-1, 1):
            stitch(c, apex, (128 + k * 26, g), C("4a3420"))
        for dx in (-10, -3, 5, 12):
            c.fill("line", (128, g - 106, 128 + dx, g - 132), POLE[1], 2)
            c.fill("line", (128, g - 106, 128 + dx, g - 132), POLE[0], 1)
        # The door flap pinned open.
        c.fill("poly", [(112, g), (128, g - 44), (144, g)], C("1e1610"))
        hide(c, [(128, g - 44), (144, g), (152, g - 4), (134, g - 40)], HIDES[1], seed + 3)
        skull(c, 128, g - 58)
        foot = (78, 178, 18)
    elif kind == "ridge":
        # A ridge tent seen as it stands: its front gable and the long side
        # sloping away up the screen.
        c.shadow(134, g - 12, 60, 14, 70)
        d = 40
        fl, fr, apex = (72, g), (132, g), (102, g - 70)
        hide(c, [fr, apex, (apex[0] + d, apex[1] - d // 2), (fr[0] + d, fr[1] - d // 2)], HIDES[1], seed, light=(0.6, -0.8))
        for k in range(1, 5):
            t = k / 5
            a = (round(apex[0] + (fr[0] - apex[0]) * t), round(apex[1] + (fr[1] - apex[1]) * t))
            stitch(c, a, (a[0] + d, a[1] - d // 2))
        hide(c, [fl, apex, fr], HIDES[0], seed + 1)
        c.fill("poly", [(90, g), (102, g - 40), (114, g)], C("1e1610"))
        c.fill("line", (apex[0], apex[1], apex[0] + d, apex[1] - d // 2), POLE[0], 2)
        for (x, y) in (apex, (apex[0] + d, apex[1] - d // 2)):
            c.fill("line", (x - 6, y - 8, x + 6, y + 6), POLE[1], 2)
            c.fill("line", (x + 6, y - 8, x - 6, y + 6), POLE[1], 2)
        for x in (fl[0] - 6, fr[0] + d + 8):
            c.fill("line", (x, g - 2, x + (6 if x < 100 else -6), g - 22), C("8a7a5a"))
        foot = (72, 172, d)
    elif kind == "lean":
        c.shadow(130, g - 4, 58, 10, 70)
        hide(c, [(70, g), (82, g - 74), (186, g - 52), (186, g)], HIDES[2], seed)
        for x in range(90, 182, 14):
            stitch(c, (x, g - 70 + (x - 82) // 5), (x + 2, g - 2))
        for (x, top) in ((82, g - 74), (186, g - 52)):
            c.fill("rect", (x - 1, top, x + 2, g), POLE[1])
            c.fill("rect", (x - 1, top, x - 1, g), POLE[0])
        c.fill("ellipse", (104, g - 24, 148, g + 2), C("4a4a4a"))
        for x in range(110, 144, 5):
            c.fill("ellipse", (x, g - 12, x + 6, g - 6), C("5a5a5a"))
        for y in range(g - 20, g - 6):
            for x in range(116, 136):
                if (x - 126) ** 2 / 100 + (y - (g - 8)) ** 2 / 120 <= 1:
                    c.lit(x, y, C("ffd060") if y > g - 12 and x % 3 else C("ff8a30"))
        skull(c, 82, g - 82)
        foot = (70, 186, 16)
    elif kind == "yurt":
        c.shadow(130, g - 4, 64, 11, 70)
        x0, x1 = 66, 190
        for x in range(x0, x1 + 1):
            t = (x - x0) / (x1 - x0)
            light = 1.08 - 0.36 * t
            bottom = g - 6 + round(6 * math.sin(math.pi * t))
            for y in range(g - 46, bottom + 1):
                lattice = ((x + y) % 10 == 0) or ((x - y) % 10 == 0)
                colour = HIDES[0][1] if not lattice else HIDES[0][2]
                if y < g - 40:
                    colour = HIDES[1][2]
                c.put(x, y, shade(colour, light))
        for y in range(g - 92, g - 44):
            v = (y - (g - 92)) / 48
            half = 12 + (x1 - x0) / 2 * v ** 0.8 + 4
            for x in range(round(128 - half), round(128 + half) + 1):
                t = (x - (128 - half)) / (2 * half)
                k = 1.1 - 0.4 * t
                panel = int((x - 128) / max(half, 1) * 5 + 5)
                colour = HIDES[2][1] if panel % 2 else HIDES[2][0]
                if (y - (g - 92)) % 9 == 8:
                    colour = HIDES[2][2]
                c.put(x, y, shade(colour, k))
        c.fill("ellipse", (116, g - 98, 140, g - 88), POLE[1])
        c.fill("ellipse", (120, g - 96, 136, g - 90), C("2e2016"))
        for x in (80, 104, 152, 176):
            c.fill("line", (x, g - 46, x + (128 - x) // 3, g - 84), POLE[2], 1)
        c.fill("rect", (116, g - 38, 140, g - 6), C("1e1610"))
        hide(c, [(116, g - 40), (140, g - 40), (140, g - 30), (116, g - 26)], HIDES[1], seed)
        for x in (110, 146):
            c.fill("rect", (x, g - 42, x + 3, g - 4), POLE[1])
        foot = (68, 188, 18)
    else:
        # The leader's great tent: tall, striped, hung with skulls and
        # banners, its own fire glowing in the doorway.
        c.shadow(128, g - 4, 110, 13, 75)
        apex = (128, g - 180)
        hide(c, [(18, g), (68, g - 100), apex, (188, g - 100), (238, g)], HIDES[2], seed)
        for k in range(5):
            a = 28 + k * 44
            c.fill("poly", [(a, g), apex, (a + 16, g)], shade(C("6a3a2a"), 1.0 - 0.06 * k))
            stitch(c, apex, (a + 8, g), C("3a2016"))
        for (sx, sy) in ((60, g - 78), (196, g - 78), (128, g - 112)):
            skull(c, sx, sy)
        c.fill("poly", [(100, g), (128, g - 70), (156, g)], C("1e1610"))
        for y in range(g - 26, g):
            for x in range(116, 141):
                if (x - 128) ** 2 / 140 + (y - g) ** 2 / 400 <= 1:
                    c.lit(x, y, C("ffb050") if (x + y) % 3 else C("ff7a30"))
        c.fill("rect", (127, g - 222, 129, g - 176), POLE[1])
        c.fill("poly", [(130, g - 222), (166, g - 212), (130, g - 200)], C("4a8a3a"))
        c.fill("line", (130, g - 218, 156, g - 212), C("6aaa52"))
        skull(c, 140, g - 211)
        for x in (10, 244):
            c.fill("rect", (x - 1, g - 64, x + 1, g), POLE[1])
            skull(c, x, g - 68)
            c.fill("poly", [(x + (2 if x < 100 else -2), g - 60), (x + (18 if x < 100 else -18), g - 56), (x + (2 if x < 100 else -2), g - 40)], C("b8443a"))
        foot = (24, 232, 24)
    c.outline()
    FOOTPRINTS[(3, seed)] = foot
    DOORS[(3, seed)] = 128
    return c


# ------------------------------------------------------------------ castle
# The king's castle, at the same scale as the houses: a curtain wall with
# its gatehouse to you and a side wall running back east, round towers at
# its corners with cone roofs and pennants, and the tall keep rising behind.
CW, CH = 512, 384
CG = 376            # the castle's ground row; its gate's middle is column 256
CASTLE_STONE = ramp("bcb8c4", "928e9c", "64606e")
CASTLE_ROOF = ramp("7a8cc8", "52649e", "34406e")
BANNER = ramp("d04a4a", "a8343a", "70202a")


def merlons(c, x0, x1, top, stone, step=9, w=5, h=6):
    """Battlements along a wall top: square merlons lit on top and left."""
    for x in range(x0, x1 - w + 2, step):
        c.fill("rect", (x, top - h, x + w - 1, top - 1), stone[1])
        c.fill("rect", (x, top - h, x + w - 1, top - h), shade(stone[0], 1.1))
        c.fill("rect", (x, top - h, x, top - 1), stone[0])
        c.fill("rect", (x + w - 1, top - h + 1, x + w - 1, top - 1), stone[2])


def wall_walk(c, x0, x1, top, depth, stone):
    """The top of a wall seen from above: a strip going back `depth`."""
    for u in range(depth):
        y = top - back(u) - 1
        for x in range(x0 + u, x1 + u + 1):
            # Flagstones, a joint every few pixels each way.
            joint = (x - u * 0) % 12 == 0 or u % 8 == 7
            c.put(x, y, shade(stone[1] if not joint else stone[2], 1.06 - 0.003 * u))


def machicolations(c, x0, x1, y, stone, step=6):
    """A row of stone brackets under a parapet, dark drop-holes between."""
    for x in range(x0, x1 + 1):
        k = (x - x0) % step
        if k in (0, 1):
            c.put(x, y, C("1c1a22"))
            c.put(x, y + 1, C("1c1a22"))
            c.put(x, y + 2, shade(stone[2], 0.8))
        else:
            c.put(x, y, shade(stone[0], 1.05))
            c.put(x, y + 1, stone[1])
            c.put(x, y + 2, stone[2] if k == step - 1 else stone[1])
            if k == 2:
                c.put(x, y + 3, stone[2])
    for x in range(x0 - 1, x1 + 2):
        c.put(x, y - 1, shade(stone[2], 0.85))


def plinth(c, x0, x1, base, h, stone, seed=0):
    """A sloping foot of darker, bigger stones along the bottom of a wall."""
    for x in range(x0, x1 + 1):
        for y in range(base - h, base):
            joint = (y - (base - h)) % 5 == 4 or (x * 2 + ((y - base) // 5) * 7 + seed) % 15 == 0
            c.put(x, y, shade(stone[2] if joint else stone[1], 0.82))
        c.put(x, base - h - 1, shade(stone[0], 1.0))


def ivy(c, x, y, h, seed):
    """Ivy climbing a wall from its foot: a stem and clusters of leaves."""
    r = random.Random(seed)
    leaves = [C("3e6a34"), C("54883e"), C("2a4a26")]
    sx = x
    for k in range(h):
        sx += r.choice((-1, 0, 0, 1))
        yy = y - k
        if r.random() < 0.7:
            for _ in range(2):
                c.put(sx + r.randint(-3, 3), yy + r.randint(-1, 1), leaves[r.randrange(3)])
        c.put(sx, yy, C("4a3a24"))


def arrow_slit(c, x, y, h=10):
    c.fill("rect", (x, y, x + 1, y + h), C("1a1820"))
    c.fill("rect", (x - 1, y + h // 2 - 1, x + 2, y + h // 2), C("1a1820"))


def round_tower(c, cx, base, r, height, stone, roof, seed, flag=True, cone=None, grand=False):
    """A round tower: coursed stone shaded as a cylinder, a crown of
    merlons, a cone roof of slates lit on the left, a pennant on top."""
    top = base - height
    for x in range(cx - r, cx + r + 1):
        t = (x - (cx - r)) / (2 * r)
        k = 0.88 + 0.32 * math.sin(math.pi * min(t * 1.6, 1.0)) - 0.4 * max(0.0, t - 0.55)
        sag = int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 0.5)) ** 2)) * r * 0.25))
        for y in range(top, base + sag):
            row = (y - top) // 7
            joint = (x * 3 + row * 11 + seed) % 13 == 0 or (y - top) % 7 == 6
            tone = stone[2] if joint else stone[1] if (row + x // 9) % 3 else shade(stone[1], 0.95)
            c.put(x, y, shade(tone, k))
    # The crown: a lip that juts out a little, merlons round it.
    for x in range(cx - r - 3, cx + r + 4):
        t = (x - (cx - r - 3)) / (2 * r + 6)
        k = 1.05 - 0.35 * t
        sag = int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 3.5)) ** 2)) * (r + 3) * 0.25))
        for y in range(top - 4, top + 2 + sag):
            c.put(x, y, shade(stone[1] if y > top - 4 else stone[0], k))
        if (x - cx) % 8 in (0, 1, 2, 3) and abs(x - cx) < r + 2:
            for y in range(top - 10, top - 4):
                c.put(x, y, shade(stone[0] if (x - cx) % 8 == 0 else stone[1], k))
    if grand:
        # Brackets under the crown, and a sloping foot of bigger stones.
        for x in range(cx - r, cx + r + 1):
            t = (x - (cx - r)) / (2 * r)
            k = 1.0 - 0.35 * t
            sag = int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 0.5)) ** 2)) * r * 0.25))
            y = top + 2 + sag
            if (x - cx) % 6 in (0, 1):
                c.put(x, y, C("1c1a22")); c.put(x, y + 1, C("1c1a22"))
            else:
                c.put(x, y, shade(stone[0], k)); c.put(x, y + 1, shade(stone[1], k)); c.put(x, y + 2, shade(stone[2], k))
            for yy in range(base - 12 + sag, base + sag):
                joint = (yy - base) % 5 == 0 or (x * 2 + yy // 5 * 7) % 13 == 0
                c.put(x, yy, shade(stone[2] if joint else stone[1], k * 0.82))
            c.put(x, base - 13 + sag, shade(stone[0], k))
    for wy in (top + 24, top + 62):
        if wy < base - 20:
            window(c, cx - 4, wy, 8, 14, frame=C("3a3640"), arched=True, sill=False)
    arrow_slit(c, cx + r // 2, top + 44)
    if cone is None:
        cone = int(r * 2.1)
    apex = (cx, top - 8 - cone)
    for x in range(cx - r - 5, cx + r + 6):
        t = (x - (cx - r - 5)) / (2 * r + 10)
        edge = top - 8 + int(round(math.sqrt(max(0.0, 1 - ((x - cx) / (r + 5.5)) ** 2)) * (r + 5) * 0.25))
        ytop = apex[1] + abs(x - cx) * cone / (r + 5)
        for y in range(int(ytop), edge + 1):
            colour = roof[0] if t < 0.35 else roof[1] if t < 0.7 else roof[2]
            if (y - apex[1]) % 5 == 4:
                colour = shade(roof[2], 0.85)
            elif (x + ((y - apex[1]) // 5) * 3) % 7 == 0:
                colour = shade(colour, 0.9)
            c.put(x, y, colour)
    if flag:
        c.fill("line", (apex[0], apex[1], apex[0], apex[1] - 16), C("5a4a3a"))
        c.fill("poly", [(apex[0] + 1, apex[1] - 16), (apex[0] + 16, apex[1] - 12), (apex[0] + 9, apex[1] - 10), (apex[0] + 16, apex[1] - 7), (apex[0] + 1, apex[1] - 8)], BANNER[1])
        c.fill("line", (apex[0] + 1, apex[1] - 16, apex[0] + 14, apex[1] - 13), BANNER[0])


def side_wall(c, x, base, depth, height, stone, seed, slits=True, walk=8):
    """A wall going back east from column `x`: drawn flat, laid onto its
    slant, darker as it goes back, battlements along its top."""
    f = Face(depth, height + 8)
    blocks(f, 0, depth - 1, 8, height + 7, stone, seed, rows=(6, 5), sizes=(8, 14))
    merlons(f, 1, depth - 1, 8, stone)
    if slits:
        for u in range(14, depth - 8, 22):
            arrow_slit(f, u, 28)
    paste_side(c, x, base - height - 8 + 1, f, 0.74)


def castle():
    """The castle in three-quarter top-down view: the front curtain wall and
    its gatehouse square to you, the side walls running back up the screen
    as battlemented walks, the back wall behind, a courtyard between, the
    keep rising in the middle under a slate roof seen from above, and a
    round tower with a cone roof at each corner."""
    import houses_topdown as td
    c = Face(CW, CH)
    G = CG
    stone = CASTLE_STONE
    roof = CASTLE_ROOF
    x0, x1 = 116, 396
    back = G - 150             # the back wall's foot
    wall_h = 70
    c.shadow(256, G - 4, 170, 12, 70)
    # The courtyard floor between the walls.
    for y in range(back, G - wall_h + 2):
        for x in range(x0, x1 + 1):
            joint = (x + (y // 8) * 5) % 12 == 0 or y % 8 == 0
            c.put(x, y, shade(C("8a8478") if not joint else C("6a645a"), 1.0 - 0.15 * (G - wall_h - y) / 150))
    # The back wall: its face toward the courtyard, battlements on top.
    td.wall(c, x0, x1, back - wall_h, back, td.stone_skin(stone, 51, sparse=False))
    wall_walk(c, x0, x1, back - wall_h, 10, stone)
    merlons(c, x0, x1 + 1, back - wall_h, stone)
    # The far corner towers.
    round_tower(c, x0, back, 24, 120, stone, roof, 7, grand=True)
    round_tower(c, x1, back, 24, 120, stone, roof, 9, grand=True)
    # The side walls running back: their walks seen from above.
    for sx in (x0 - 7, x1 - 7):
        for y in range(back - wall_h, G - wall_h):
            for x in range(sx, sx + 15):
                edge = x in (sx, sx + 14)
                colour = stone[2] if edge else shade(stone[0] if (y // 10 + x // 7) % 2 else stone[1], 1.04)
                c.put(x, y, colour)
            if (y // 9) % 2 == 0:
                c.put(sx + 1, y, shade(stone[0], 1.15))
                c.put(sx + 13, y, stone[1])
    # Life in the courtyard: a well on the left, barrels and crates
    # stacked on the right.
    yard = G - wall_h - 6
    wood = ramp("a87a4e", "7e5634", "56381e")
    wx, wy = 170, yard - 10
    c.fill("ellipse", (wx - 9, wy - 4, wx + 9, wy + 4), stone[1])
    c.fill("ellipse", (wx - 6, wy - 2, wx + 6, wy + 2), C("1c2430"))
    c.fill("rect", (wx - 9, wy, wx + 9, wy + 8), stone[1])
    c.fill("rect", (wx - 9, wy + 7, wx + 9, wy + 8), stone[2])
    c.fill("rect", (wx - 8, wy - 16, wx - 7, wy), wood[1])
    c.fill("rect", (wx + 7, wy - 16, wx + 8, wy), wood[2])
    c.fill("poly", [(wx - 11, wy - 15), (wx, wy - 22), (wx + 11, wy - 15)], C("8a4a3a"))
    for bx, by in ((330, yard - 2), (339, yard - 2), (334, yard - 11)):
        c.fill("ellipse", (bx - 4, by - 9, bx + 4, by), wood[1])
        c.fill("rect", (bx - 4, by - 6, bx + 4, by - 6), C("44484f"))
        c.fill("rect", (bx - 4, by - 3, bx + 4, by - 3), C("44484f"))
        c.put(bx - 2, by - 8, wood[0])
    for cx_, cy_ in ((356, yard - 2), (364, yard - 2), (360, yard - 10)):
        c.fill("rect", (cx_ - 4, cy_ - 8, cx_ + 4, cy_), wood[1])
        c.fill("rect", (cx_ - 4, cy_ - 8, cx_ + 4, cy_ - 8), wood[0])
        c.fill("line", (cx_ - 4, cy_ - 7, cx_ + 4, cy_ - 1), wood[2])
    # The keep: a tall hall in the courtyard, its slate roof from above.
    kx0, kx1 = 196, 316
    kbase = G - 90
    kh = 104
    ktop = kbase - kh
    td.wall(c, kx0, kx1, ktop, kbase, td.stone_skin(stone, 61, sparse=False))
    for wx in (kx0 + 14, 250, kx1 - 24):
        window(c, wx, ktop + 18, 10, 16, frame=C("3a3640"), arched=True, sill=False)
        window(c, wx, ktop + 56, 10, 16, frame=C("3a3640"), arched=True, sill=False)
    kroof = td.Roof(ktop - 60 * 0.62, 70, 0.62, 74, cx=256)
    td.draw_roof(c, kroof, td.skin("slate", roof, 5), [roof[0], roof[1], roof[2]], ramp("8a8494", "66606e", "44404c"))
    td.gable(c, kroof, kx0, kx1, ktop, td.stone_skin(stone, 62, sparse=False))
    td.bargeboards(c, kroof, ramp("8a8494", "66606e", "44404c"), 5)
    c.fill("rect", (kx0 - 2, ktop - 2, kx1 + 2, ktop + 2), stone[0])
    # A round rose window in the gable, lit from within.
    rcx, rcy = 256, ktop - 15
    c.fill("ellipse", (rcx - 9, rcy - 9, rcx + 9, rcy + 9), stone[0])
    c.fill("ellipse", (rcx - 7, rcy - 7, rcx + 7, rcy + 7), C("3a3640"))
    c.fill("ellipse", (rcx - 6, rcy - 6, rcx + 6, rcy + 6), C("e8b860"))
    for k in range(8):
        a = k * math.pi / 4
        c.fill("line", (rcx, rcy, rcx + round(math.cos(a) * 6), rcy + round(math.sin(a) * 6)), C("3a3640"))
    c.fill("ellipse", (rcx - 2, rcy - 2, rcx + 2, rcy + 2), C("c84a4a"))
    # Turrets at the keep's front corners, slender with tall cones.
    for tx, sd in ((kx0, 13), (kx1, 17)):
        round_tower(c, tx, kbase, 11, kh + 22, stone, roof, sd, flag=False, cone=44)
    fx, fy = 256, int(kroof.top) - 6
    c.fill("line", (fx, fy, fx, fy - 30), C("5a4a3a"))
    c.fill("poly", [(fx + 1, fy - 30), (fx + 26, fy - 25), (fx + 1, fy - 18)], BANNER[1])
    # The front curtain wall: its walk, battlements, slits.
    wall_walk(c, x0, x1, G - wall_h, 10, stone)
    td.wall(c, x0, x1, G - wall_h, G - 1, td.stone_skin(stone, 42, sparse=False))
    merlons(c, x0, x1 + 1, G - wall_h, stone)
    machicolations(c, x0, x1, G - wall_h + 1, stone)
    plinth(c, x0, x1, G, 10, stone, 3)
    for x in (148, 178, 334, 364):
        arrow_slit(c, x, G - 50, 12)
    ivy(c, 150, G - 2, 40, 5)
    ivy(c, 352, G - 2, 30, 9)
    r = random.Random(4)
    for x in range(x0, x1, 3):
        if r.random() < 0.35:
            c.put(x, G - 1 - r.randint(0, 2), C("6a8a44"))
    # The gatehouse: taller, the gate with its portcullis half up, the
    # king's arms above, banners and torches.
    gx0, gx1 = 216, 296
    gh = 112
    gtop = G - gh
    wall_walk(c, gx0, gx1, gtop, 14, stone)
    td.wall(c, gx0, gx1, gtop, G - 1, td.stone_skin(stone, 44, sparse=False))
    merlons(c, gx0, gx1 + 1, gtop, stone)
    machicolations(c, gx0, gx1, gtop + 1, stone)
    plinth(c, gx0, gx1, G, 12, stone, 7)
    ax0, ax1 = 236, 276
    arch_top = G - 62
    for x in range(ax0 - 5, ax1 + 6):
        for y in range(arch_top - 6, G):
            dx = (x - 256) / 25.5
            inside = (dx * dx + ((y - (arch_top + 20)) / 26.0) ** 2 <= 1) if y < arch_top + 20 else abs(x - 256) <= 25
            if inside:
                c.put(x, y, shade(stone[0], 1.12 if (x + y // 4) % 6 else 0.9))
    for x in range(ax0, ax1 + 1):
        for y in range(arch_top, G):
            dx = (x - 256) / 20.5
            inside = (dx * dx + ((y - (arch_top + 20)) / 20.0) ** 2 <= 1) if y < arch_top + 20 else True
            if inside:
                c.put(x, y, C("1c1a22") if y > arch_top + 14 else C("2a2632"))
    py = arch_top + 26
    for x in range(ax0 + 2, ax1 - 1, 5):
        c.fill("rect", (x, arch_top + 6, x + 1, py), C("5a5660"))
        c.put(x, py + 1, C("8a8690"))
    for y in range(arch_top + 10, py, 6):
        c.fill("rect", (ax0 + 1, y, ax1 - 1, y), C("4a4650"))
    sx, sy = 256, gtop + 22
    c.shade("poly", [(sx - 9, sy - 9), (sx + 9, sy - 9), (sx + 9, sy + 2), (sx, sy + 11), (sx - 9, sy + 2)], ramp("5a74c0", "3a50a0", "26346c"), dither=False)
    c.fill("poly", [(sx - 6, sy + 1), (sx - 6, sy - 5), (sx - 3, sy - 2), (sx, sy - 7), (sx + 3, sy - 2), (sx + 6, sy - 5), (sx + 6, sy + 1)], C("e8c060"))
    for bx in (gx0 + 6, gx1 - 16):
        c.shade("rect", (bx, gtop + 12, bx + 10, gtop + 48), BANNER, dither=False)
        c.fill("poly", [(bx, gtop + 48), (bx + 5, gtop + 43), (bx + 10, gtop + 48), (bx + 10, gtop + 52), (bx + 5, gtop + 47), (bx, gtop + 52)], BANNER[1])
        c.fill("ellipse", (bx + 2, gtop + 20, bx + 8, gtop + 26), C("e8c060"))
        c.fill("rect", (bx - 1, gtop + 11, bx + 11, gtop + 12), C("5a4a3a"))
    for tx in (ax0 - 10, ax1 + 8):
        c.fill("rect", (tx, G - 44, tx + 2, G - 38), C("4a3a2a"))
        c.lit(tx + 1, G - 46, C("ffe08a"))
        c.lit(tx, G - 45, C("ffb040"))
        c.lit(tx + 2, G - 45, C("ff8a30"))
    # The front corner towers, standing proud.
    round_tower(c, x0, G + 4, 28, 140, stone, roof, 3, grand=True)
    round_tower(c, x1, G + 4, 28, 140, stone, roof, 5, grand=True)
    c.outline()
    return c.img


def main():
    # The houses of the three peoples, the goblin tents and the castle, in
    # our own code in the reference pack's look (tools/buildings_own.py).
    import buildings_own as bo
    rows = [[bo.human_house(s, i) for i, s in enumerate(HUMAN)],
            [bo.elf_house(s, i) for i, s in enumerate(ELF)],
            [bo.dwarf_house(s, i) for i, s in enumerate(DWARF)],
            [bo.goblin_tent(k, i) for i, k in enumerate(bo.GOBLIN)]]
    # buildings_own records into the module copy of these tables; when this
    # file runs as a script that copy is not the one written out below.
    import generate_houses as _module
    if _module is not sys.modules[__name__]:
        for mine, theirs in ((CHIMNEYS, _module.CHIMNEYS), (DOORS, _module.DOORS), (FOOTPRINTS, _module.FOOTPRINTS)):
            mine.update(theirs)
    sheet = Image.new("RGBA", (W * 15, H * len(rows)), (0, 0, 0, 0))
    for r, row in enumerate(rows):
        for k, canvas in enumerate(row):
            sheet.paste(canvas.image(), (k * W, r * H))
    sheet.save(os.path.join(ROOT, "houses.png"))
    bo.castle().image().save(os.path.join(ROOT, "castle.png"))
    rise = GROUND - FOOT - H // 2
    lines = [
        "extends RefCounted",
        "## Written by tools/generate_houses.py. For each house, by \"people,variant\",",
        "## in pixels from the house's own position (the middle of its front, on",
        "## the ground): where smoke leaves its chimney, where its door is, and the",
        "## ground its walls stand on.",
        "",
        "## How far the art is raised so that it stands on its position.",
        "const SPRITE_Y := %d.0" % -rise,
        "",
        "## Relative to the middle of the art.",
        "const CHIMNEYS := {",
    ]
    for (people, variant), (x, y) in sorted(CHIMNEYS.items()):
        lines.append('\t"%d,%d": Vector2(%d, %d),' % (people, variant, x - W // 2, y - H // 2))
    lines += ["}", "", "## The door's middle, across from the house's position.", "const DOORS := {"]
    for (people, variant), x in sorted(DOORS.items()):
        lines.append('\t"%d,%d": %d.0,' % (people, variant, x - W // 2))
    lines += ["}", "", "## The ground the walls stand on: Rect2(left, top, width, depth).", "const FOOTPRINTS := {"]
    for (people, variant), (a, b, d) in sorted(FOOTPRINTS.items()):
        depth = (d + 1) // 2
        lines.append('\t"%d,%d": Rect2(%d, %d, %d, %d),' % (people, variant, a - W // 2, FOOT - depth - 2, b - a, depth + 2))
    lines.append("}")
    with open(os.path.join(ROOT, "..", "..", "scripts", "world", "house_art.gd"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("houses: 15 human, 15 elf, 15 dwarf, 5 goblin tents; a castle")


if __name__ == "__main__":
    main()
