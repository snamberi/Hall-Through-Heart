"""Houses in three-quarter top-down view: the house square to you, its roof
seen from above as two big tiled slopes that run back up the screen and
meet at a ridge beam down the middle; the gable end under the front of the
roof, framed by heavy bargeboards; the front wall below, timber-framed,
with its door and windows. Light comes from the upper left, so the west
slope is lit and the east slope in shade.

Shared here are only the parts of the view (the roof planes and their
skins, the ridge, the gable, the wall skins, chimney, dormer); each
people's house is put together by its own routine below.
"""
import math
import random

from generate_flora import C, ramp
from generate_houses import (Face, W, H, GROUND, shade, window, door, vines, lantern, round_tower, IRON, CHIMNEYS, DOORS,
                             FOOTPRINTS)

CX = W // 2
BLUE_GLASS = (C("9adcf4"), C("4a9ad8"), C("2a5a9a"))
TIMBER = ramp("7a5236", "5a3a24", "3a2416")


def _r(*k):
    return random.Random(hash(k))


# ------------------------------------------------------------------- roof

class Roof:
    """The geometry of a gabled roof seen from above: the ridge from `top`
    (its back) down to `apex` (its front), each slope `half` wide falling
    `k` pixels per pixel out from the ridge."""

    def __init__(self, apex, half, k, run, cx=CX):
        self.apex, self.half, self.k, self.run, self.cx = apex, half, k, run, cx
        self.top = apex - run
        self.eave = apex + half * k

    def plane(self, x, y):
        """(side, u, v) if (x, y) is on the roof: u out from the ridge,
        v down from the roof's back edge; else None."""
        u = abs(x + 0.5 - self.cx)
        if u > self.half:
            return None
        v = y - (self.top + u * self.k)
        if 0 <= v <= self.run:
            return (-1 if x < self.cx else 1, u, v)
        return None


def skin(kind, colours, seed):
    """A roof covering: returns tex(side, u, v, run) -> colour."""
    lit_ramp = colours
    dark_ramp = [shade(c, 0.78) for c in colours]

    def clay(side, u, v, run, tw=12, th=16, gap=True):
        tones = lit_ramp if side < 0 else dark_ramp
        col = int(u // tw)
        vv = v + (col % 2) * th / 2
        row = int(vv // th)
        du, dv = u % tw, vv % th
        r = _r(seed, side, col, row).random()
        # Mostly one tone, the odd tile a touch lighter or darker, a soft
        # fall of light down the slope; a stained tile only now and then.
        base = tones[1]
        if r < 0.16:
            base = shade(tones[1], 1.07)
        elif r > 0.88:
            base = shade(tones[1], 0.93)
        base = shade(base, 1.04 - 0.08 * min(1.0, v / max(run, 1)))
        # A weathered tile, darker in the roof's own colour (it used to be a
        # flat green square, which read as a leaf stuck on the roof).
        if r > 0.992:
            base = shade(tones[2], 0.92)
        # Each tile's lower edge is rounded, so the courses read as rows of
        # curved clay tiles: a dark lip along the curve, the tile below lit
        # where it shows, and the course above casting a soft shadow.
        curve = ((du - tw / 2) / (tw / 2)) ** 2 * 2.2
        if dv > th - 1 - curve:
            return shade(tones[2], 0.62)
        if dv > th - 2.2 - curve:
            return shade(base, 0.86)
        if dv < 1:
            return shade(base, 0.8)
        if dv < 2.4:
            return shade(base, 1.14)
        if (side < 0 and du > tw - 1.2) or (side > 0 and du < 1):
            return shade(tones[2], 0.78)
        if _r(seed, int(u), int(v)).random() < 0.03:
            return shade(base, 0.85)
        return base

    def slate(side, u, v, run):
        return clay(side, u, v, run, tw=10, th=12)

    def thatch(side, u, v, run):
        tones = lit_ramp if side < 0 else dark_ramp
        layer = int(v // 10)
        f = v - layer * 10
        streak = _r(seed, side, int(u) // 2, layer).random()
        colour = tones[0] if streak < 0.35 else tones[1] if streak < 0.85 else tones[2]
        if f > 8:
            colour = shade(tones[2], 0.85)
        elif f < 1.5:
            colour = shade(colour, 1.1)
        return colour

    def leaf(side, u, v, run, tw=9, th=8):
        # Overlapping leaf scales, each rounded at its lower edge.
        tones = lit_ramp if side < 0 else dark_ramp
        row = int(v // th)
        uu = u + (row % 2) * tw / 2
        col = int(uu // tw)
        du, dv = uu % tw - tw / 2, v % th
        r = _r(seed, side, col, row).random()
        base = tones[1] if r < 0.5 else tones[0] if r < 0.8 else tones[2]
        curve = (du / (tw / 2)) ** 2 * 3
        if dv > th - 1.5 - curve and dv < th - curve + 0.5:
            return shade(tones[2], 0.72)
        if abs(du) < 0.6 and dv < th - 3:
            return shade(base, 1.12)
        return base

    def turf(side, u, v, run):
        tones = lit_ramp if side < 0 else dark_ramp
        r = _r(seed, int(u) // 2, int(v) // 2).random()
        colour = tones[0] if r < 0.25 else tones[1] if r < 0.8 else tones[2]
        if _r(seed, int(u), int(v)).random() < 0.04:
            colour = C("f0e070") if side < 0 else C("c8b858")
        return colour

    return {"tile": clay, "slate": slate, "thatch": thatch, "leaf": leaf, "turf": turf}[kind]


def draw_roof(c, roof, tex, fascia, ridge, cap_end=True, curl=0):
    """Paints both slopes, the fascia along their outer sides and back
    edge, and the ridge beam down the middle."""
    for y in range(int(roof.top) - 1, int(roof.eave) + 2):
        for x in range(roof.cx - roof.half - 1, roof.cx + roof.half + 1):
            p = roof.plane(x, y)
            if p is None:
                continue
            side, u, v = p
            colour = tex(side, u, v, roof.run)
            if u > roof.half - 3:
                colour = fascia[1] if side < 0 else fascia[2]
                if u > roof.half - 1:
                    colour = shade(fascia[2], 0.8)
            elif v < 2:
                colour = fascia[0] if side < 0 else fascia[1]
            c.put(x, y, colour)
    # The ridge beam, lit on its west half; notched every few pixels.
    for y in range(int(roof.top) - 3, int(roof.apex) + 3):
        for x in range(roof.cx - 6, roof.cx + 6):
            colour = ridge[0] if x < roof.cx - 3 else ridge[1] if x < roof.cx + 3 else ridge[2]
            if x in (roof.cx - 6, roof.cx + 5):
                colour = shade(ridge[2], 0.8)
            if (y - int(roof.top)) % 11 == 10:
                colour = shade(ridge[2], 0.8)
            c.put(x, y, colour)
    if cap_end:
        c.fill("rect", (roof.cx - 7, int(roof.apex) - 2, roof.cx + 6, int(roof.apex) + 6), ridge[1])
        c.fill("rect", (roof.cx - 7, int(roof.apex) - 2, roof.cx + 6, int(roof.apex) - 2), shade(ridge[0], 1.1))
        c.fill("rect", (roof.cx - 7, int(roof.top) - 5, roof.cx + 6, int(roof.top) - 2), ridge[0])
    if curl:
        # The ridge sweeping up at its front into a carved curl.
        for k in range(curl):
            c.fill("rect", (roof.cx - 3, int(roof.apex) + 2 + k, roof.cx + 2, int(roof.apex) + 2 + k), ridge[1 if k % 3 else 0])


def bargeboards(c, roof, wood, width=5, ends=True):
    """The heavy boards along the gable's two roof edges."""
    for side in (-1, 1):
        for u in range(0, roof.half + 3):
            x = roof.cx + side * u + (0 if side > 0 else -1)
            y = roof.apex + u * roof.k
            for t in range(width):
                tone = wood[0] if t == 0 else wood[2] if t == width - 1 else wood[1]
                if side > 0:
                    tone = shade(tone, 0.85)
                c.put(x, int(round(y)) + t - 1, tone)
        if ends:
            ex = roof.cx + side * (roof.half + 2)
            ey = int(roof.eave)
            c.fill("rect", (ex - 2, ey - 1, ex + 2, ey + width + 2), wood[2])


def gable(c, roof, x0, x1, beam_y, fill):
    """The wall under the front of the roof, down to the tie beam."""
    for y in range(int(roof.apex) + 2, beam_y):
        for x in range(x0, x1 + 1):
            u = abs(x + 0.5 - roof.cx)
            if y > roof.apex + u * roof.k + 2:
                c.put(x, y, fill(x, y))


# ------------------------------------------------------------------ walls

def stone_skin(stone, seed, sparse=True):
    """Coursed stone: a flat face with a scatter of block outlines lit on
    top, as in a plastered stone wall."""
    def tex(x, y):
        row = y // 5
        off = (row % 2) * 5
        bx = (x + off) // 10
        r = _r(seed, bx, row).random()
        colour = stone[1]
        if r < (0.3 if sparse else 1.0):
            dx, dy = (x + off) % 10, y % 5
            if dy == 0:
                return shade(stone[0], 1.06)
            if dy == 4 or dx == 9:
                return shade(stone[2], 0.9)
            return stone[0] if r < 0.12 else shade(stone[1], 0.95)
        if _r(seed, x, y).random() < 0.03:
            return shade(colour, 1.06)
        return colour
    return tex


def plaster_skin(plaster, seed):
    def tex(x, y):
        r = _r(seed, x, y).random()
        return plaster[0] if r < 0.05 else plaster[2] if r < 0.1 else plaster[1]
    return tex


def plank_skin(wood, seed, width=6):
    def tex(x, y):
        k = (x // width)
        if x % width == 0:
            return shade(wood[2], 0.85)
        if x % width == 1:
            return wood[0]
        r = _r(seed, k).random()
        base = wood[1] if r < 0.6 else shade(wood[1], 0.93)
        if _r(seed, x, y // 3).random() < 0.02:
            return wood[2]
        return base
    return tex


def wall(c, x0, x1, y0, y1, tex):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            c.put(x, y, tex(x, y))


def timber_frame(c, x0, x1, y0, y1, storeys, timber=TIMBER, posts=(), beam=5):
    """Corner posts, a tie beam at the top, a beam between storeys, extra
    posts at `posts`, each lit on its left/top."""
    def post(x, a, b, w=5):
        c.fill("rect", (x, a, x + w - 1, b), timber[1])
        c.fill("rect", (x, a, x, b), timber[0])
        c.fill("rect", (x + w - 1, a, x + w - 1, b), timber[2])

    def rail(y, a, b, h=beam):
        c.fill("rect", (a, y, b, y + h - 1), timber[1])
        c.fill("rect", (a, y, b, y), timber[0])
        c.fill("rect", (a, y + h - 1, b, y + h - 1), timber[2])
    rail(y0, x0 - 2, x1 + 2)
    if storeys == 2:
        rail((y0 + y1) // 2 - 2, x0, x1)
    for x in (x0, x1 - 4) + tuple(posts):
        post(x, y0 + beam, y1)


def foundation(c, x0, x1, y1, stone, h=7, seed=0):
    """A footing of rounded fieldstones set in dark mortar: each stone lit
    along its top and left, shaded on its lower right, its corners worn
    round, in two courses when the footing is tall enough."""
    r = random.Random(seed)
    mortar = shade(stone[2], 0.62)
    c.fill("rect", (x0 - 2, y1 - h + 1, x1 + 2, y1), mortar)
    courses = [(y1 - h + 1, y1)] if h < 8 else [(y1 - h + 1, y1 - h // 2), (y1 - h // 2 + 1, y1)]
    for ci, (ya, yb) in enumerate(courses):
        x = x0 - 2 - (r.randint(0, 4) if ci else 0)
        while x <= x1 + 2:
            w = r.randint(6, 11)
            xa, xb = max(x, x0 - 2), min(x + w - 2, x1 + 2)
            tone = r.choice([stone[0], stone[1], stone[1], shade(stone[1], 0.92)])
            for yy in range(ya, yb + 1):
                for xx in range(xa, xb + 1):
                    corner = (xx in (xa, xb)) and (yy in (ya, yb))
                    if corner and xb - xa > 2:
                        continue
                    col = tone
                    if yy == ya or xx == xa:
                        col = shade(tone, 1.16)
                    if yy == yb or xx == xb:
                        col = shade(tone, 0.74)
                    c.put(xx, yy, col)
            x += w


def eave_shadow(c, x0, x1, y, depth=4):
    """The shade the roof's overhang throws on the top of the wall: darkest
    right under the eave, thinning out in an ordered dither."""
    for k in range(depth):
        for x in range(x0, x1 + 1):
            if k >= 2 and (x + k) % 2:
                continue
            px = c.img.getpixel((x, y + k))
            if px[3]:
                c.img.putpixel((x, y + k), shade(px, 0.72 if k < 2 else 0.86))


def quoins(c, x0, x1, y0, y1, stone):
    """Corner stones jutting out at the wall's two edges."""
    for side, x in ((-1, x0 - 2), (1, x1 - 1)):
        for k, y in enumerate(range(y0 + 2, y1 - 6, 8)):
            w = 4 if k % 2 else 3
            xa = x if side < 0 else x - w + 3
            c.fill("rect", (xa, y, xa + w, y + 5), stone[0] if side < 0 else stone[1])
            c.fill("rect", (xa, y + 5, xa + w, y + 5), shade(stone[2], 0.8))


def chimney(c, x, base_y, height, stone, ember=False, w=14):
    """A stone chimney standing on a slope: its face, a lighter cap with a
    dark mouth seen from above. Returns where its smoke leaves."""
    top = base_y - height
    for yy in range(top, base_y + 1):
        for xx in range(x, x + w):
            row = (yy - top) // 5
            joint = (yy - top) % 5 == 4 or (xx + row * 4) % 8 == 0
            tone = stone[2] if joint else stone[0] if xx < x + 3 else stone[1]
            c.put(xx, yy, tone)
    c.fill("rect", (x - 2, top - 7, x + w + 1, top), shade(stone[0], 1.1))
    c.fill("rect", (x - 2, top, x + w + 1, top + 1), stone[2])
    c.fill("rect", (x + 1, top - 5, x + w - 2, top - 2), C("1e1a20"))
    if ember:
        c.put(x + 4, top - 4, C("ff8a30"))
        c.put(x + 7, top - 3, C("ffd060"))
    return (x + w // 2, top - 9)


def dormer(c, roof, x, y, colours, kind, seed, glass=BLUE_GLASS):
    """A small gabled window standing out of the lit slope."""
    w = 22
    tex = skin(kind, colours, seed)
    cap = Roof(y - 6, w // 2 + 3, 0.7, 14)
    for yy in range(int(cap.top), int(cap.eave) + 2):
        for xx in range(-cap.half - 1, cap.half + 1):
            u = abs(xx + 0.5)
            v = yy - (cap.top + u * cap.k)
            if u <= cap.half and 0 <= v <= cap.run:
                c.put(x + xx, yy, tex(-1 if xx < 0 else 1, u + 50, v, cap.run))
    c.fill("rect", (x - w // 2 + 2, y, x + w // 2 - 3, y + 16), TIMBER[1])
    window(c, x - 6, y + 2, 12, 12, frame=TIMBER[2], glass=glass, sill=False)
    for side in (-1, 1):
        for u in range(cap.half + 2):
            c.put(x + side * u, int(y - 6 + u * cap.k), TIMBER[0] if side < 0 else TIMBER[2])
            c.put(x + side * u, int(y - 5 + u * cap.k), TIMBER[1])


def ground_shadow(c, x0, x1):
    c.shadow((x0 + x1) // 2 + 6, GROUND - 2, (x1 - x0) // 2 + 14, 9, 70)


def record(people, seed, x0, x1, run, door_x, smoke=None):
    DOORS[(people, seed)] = door_x
    FOOTPRINTS[(people, seed)] = (x0, x1 + 1, int(run * 1.4))
    if smoke:
        CHIMNEYS[(people, seed)] = smoke


# ================================================================== human

HUMAN_SKINS = {
    "red": (ramp("e08a62", "c0603e", "8a3e28"), "tile"), "orange": (ramp("f4c070", "e09048", "b0602e"), "tile"),
    "slate": (ramp("9aa2b4", "727c90", "4e5668"), "slate"), "thatch": (ramp("e4c47c", "c09a52", "86662e"), "thatch"),
    "blue": (ramp("84a0d0", "5a76aa", "3a5078"), "slate"), "green": (ramp("90b070", "6a8a52", "46603a"), "tile"),
    "brown": (ramp("b48c66", "8a6644", "5e442c"), "tile"),
}
HUMAN_STONE = ramp("a49cbc", "8a82a4", "625a7c")


def human_house(spec, seed):
    """A human house: a timber-framed front of stone or plaster, a steep
    gabled roof of clay tiles, slates or thatch seen from above, its gable
    with a small window, a chimney on a slope, the door and windows below,
    and whatever this house has of its own (a sign, a porch, flower boxes,
    a dormer, a stair tower, a woodshed, vines)."""
    c = Face(W, H)
    ww = spec["w"]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    storeys = spec["storeys"]
    wall_h = 46 if storeys == 1 else 78
    beam_y = GROUND - wall_h
    k = 0.78
    over = 10
    half = ww // 2 + over
    apex = beam_y - (ww // 2) * k
    run = min(int(ww * 0.8), int(apex) - 10)
    roof_colours, kind = HUMAN_SKINS[spec["roof"]]
    stone_wall = spec["roof"] in ("slate", "blue") or spec.get("stone")
    plaster = ramp(spec["plaster"], spec["plaster"], spec["plaster"])
    plaster = [shade(plaster[0], 1.04), plaster[1], shade(plaster[2], 0.88)]
    face_tex = stone_skin(HUMAN_STONE, seed) if stone_wall else plaster_skin(plaster, seed)
    ground_shadow(c, x0 - over, x1 + over)
    shutters = None
    if spec.get("shutters"):
        sc = C(spec["shutters"])
        shutters = [shade(sc, 1.15), sc, shade(sc, 0.7)]
    box = [C("e88aa0"), C("f4d860"), C("c8a0f0"), C("f8f4ec")] if spec.get("box") else None

    if spec.get("tower"):
        round_tower(c, x0 - 4, GROUND, 18, wall_h + 52, HUMAN_STONE, roof_colours, seed, flag=True, cone=46)
    if spec.get("lean"):
        lx0, lx1 = x1 - 6, x1 + 30
        wall(c, lx0, lx1, GROUND - 30, GROUND - 1, plank_skin(TIMBER, seed))
        c.fill("rect", (lx0 + 4, GROUND - 24, lx1 - 4, GROUND - 2), C("2e2016"))
        for row in range(3):
            for kx in range(4):
                lx, ly = lx0 + 9 + kx * 6 + (row % 2) * 3, GROUND - 6 - row * 6
                c.fill("ellipse", (lx - 3, ly - 3, lx + 3, ly + 3), C("b8946a"))
                c.put(lx, ly, C("8a6a44"))
        c.fill("poly", [(lx0 - 2, GROUND - 32), (lx1 + 4, GROUND - 32), (lx1 + 4, GROUND - 40), (lx0 - 2, GROUND - 46)], roof_colours[1])

    # The front wall, its skin, frame and footing.
    wall(c, x0, x1, beam_y, GROUND - 1, face_tex)
    foundation(c, x0, x1, GROUND - 1, HUMAN_STONE, 12, seed)
    mid_posts = ()
    if ww >= 140:
        mid_posts = (CX - 2,) if storeys == 1 else (x0 + ww // 3, x1 - ww // 3 - 3)
    timber_frame(c, x0, x1, beam_y, GROUND - 8, storeys, posts=mid_posts)
    if stone_wall:
        quoins(c, x0, x1, beam_y + 5, GROUND - 8, HUMAN_STONE)
    eave_shadow(c, x0, x1, beam_y + 5, 5)

    # The roof and the gable end beneath its front.
    roof = Roof(apex, half, k, run)
    draw_roof(c, roof, skin(kind, roof_colours, seed), [shade(roof_colours[0], 0.9), roof_colours[2], shade(roof_colours[2], 0.8)], TIMBER)
    gable(c, roof, x0, x1, beam_y, face_tex)
    gy = int((apex + beam_y) / 2) - 4
    if storeys == 2 or spec.get("dormer"):
        window(c, CX - 9, gy - 4, 18, 14, frame=TIMBER[2], glass=BLUE_GLASS, sill=TIMBER[1], lintel=TIMBER[1])
    else:
        c.fill("ellipse", (CX - 6, gy - 2, CX + 6, gy + 10), TIMBER[1])
        c.fill("ellipse", (CX - 4, gy, CX + 4, gy + 8), BLUE_GLASS[1])
        c.fill("rect", (CX, gy, CX, gy + 8), TIMBER[2])
    for side in (-1, 1):
        px = CX + side * (ww // 4) - 2
        top = int(apex + abs(px + 2 - CX) * k) + 4
        c.fill("rect", (px, top, px + 4, beam_y), TIMBER[1])
        c.fill("rect", (px, top, px, beam_y), TIMBER[0])
    bargeboards(c, roof, TIMBER)
    smoke = None
    if spec.get("chimney"):
        chx = CX + half // 2 - 2
        base = int(roof.top + (chx + 7 - CX) * k + run * 0.55)
        smoke = chimney(c, chx, base, 22 + storeys * 6, HUMAN_STONE, ember=spec.get("ember", False))
    if spec.get("dormer"):
        dormer(c, roof, CX - half // 2, int(roof.top + (half // 2) * k + run * 0.35), roof_colours, kind, seed)

    # The door, windows and the rest of the front.
    floor_y = GROUND - 7
    if ww < 126 or spec.get("sign"):
        door_cx = door(c, x0 + 12, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, step=HUMAN_STONE[1])
        window(c, x1 - 34, floor_y - 34, 22, 18, frame=TIMBER[2], glass=BLUE_GLASS, shutters=shutters, box=box, sill=TIMBER[1])
    else:
        door_cx = door(c, CX - 11, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, step=HUMAN_STONE[1])
        for wx in (x0 + 12, x1 - 32):
            window(c, wx, floor_y - 34, 20, 18, frame=TIMBER[2], glass=BLUE_GLASS, shutters=shutters, box=box, sill=TIMBER[1])
    if storeys == 2:
        wy = beam_y + 10
        spots = (x0 + 14, x1 - 32) if ww < 150 else (x0 + 14, CX - 10, x1 - 32)
        for wx in spots:
            window(c, wx, wy, 20, 18, frame=TIMBER[2], glass=BLUE_GLASS, box=box if wx != CX - 10 else None, sill=TIMBER[1])
    if spec.get("porch"):
        py = floor_y - 46
        for px in (door_cx - 18, door_cx + 15):
            c.fill("rect", (px, py, px + 2, floor_y), TIMBER[1])
            c.fill("rect", (px, py, px, floor_y), TIMBER[0])
        tex = skin(kind, roof_colours, seed + 3)
        for yy in range(py - 10, py + 2):
            for xx in range(door_cx - 22, door_cx + 21):
                c.put(xx, yy, tex(-1, xx - door_cx + 100, (yy - py + 10) * 1.6, 20))
        c.fill("rect", (door_cx - 22, py + 2, door_cx + 20, py + 4), TIMBER[2])
    if spec.get("sign"):
        sx, sy = x1 - 4, floor_y - 52
        c.fill("rect", (sx, sy, sx + 22, sy + 2), TIMBER[2])
        for kx in (sx + 7, sx + 18):
            c.fill("rect", (kx, sy + 3, kx, sy + 6), C("2e2420"))
        c.fill("rect", (sx + 4, sy + 7, sx + 22, sy + 22), C("c8a070"))
        c.fill("rect", (sx + 4, sy + 7, sx + 22, sy + 7), C("e0c090"))
        c.fill("rect", (sx + 4, sy + 22, sx + 22, sy + 22), C("6e5434"))
        mark = spec["sign"]
        if mark == "inn":
            c.fill("rect", (sx + 9, sy + 11, sx + 16, sy + 18), C("e8c060"))
            c.fill("rect", (sx + 17, sy + 12, sx + 18, sy + 16), C("e8c060"))
            c.fill("rect", (sx + 9, sy + 11, sx + 16, sy + 12), C("fff8e0"))
        elif mark == "smith":
            c.fill("rect", (sx + 8, sy + 12, sx + 18, sy + 14), C("9aa4b0"))
            c.fill("rect", (sx + 11, sy + 15, sx + 15, sy + 18), C("7a8490"))
        else:
            c.fill("ellipse", (sx + 8, sy + 11, sx + 18, sy + 19), C("e0a860"))
            c.fill("line", (sx + 10, sy + 13, sx + 16, sy + 13), C("f8d8a0"))
    if spec.get("vines"):
        vines(c, x0 + 2, x1 - 2, beam_y + 6, floor_y, seed, 5)
    lantern(c, door_cx + 16, floor_y - 40, chain=4)
    c.outline()
    record(0, seed, x0 - (24 if spec.get("tower") else 0), x1 + (30 if spec.get("lean") else 0), run, door_cx, smoke)
    return c


# ==================================================================== elf

ELF_SKINS = [ramp("a8d898", "6aaa6a", "3e7450"), ramp("9ad8d0", "58aaa4", "327472"), ramp("dce4ec", "a4b0c4", "6a7890"),
             ramp("f0c870", "c8963e", "8a5a22"), ramp("c4dc84", "88ac4e", "52722c")]
BIRCH = ramp("f6f2e8", "e0dace", "b4ae9e")
LIVING = ramp("b0926a", "86684a", "5a4430")
ELF_GLASS = (C("e4fff8"), C("a8ecdc"), C("62b8b0"))


def birch_skin(seed):
    """Pale birch boards, standing upright, with the dark marks of birch
    bark here and there."""
    def tex(x, y):
        if x % 9 == 0:
            return BIRCH[2]
        r = _r(seed, x // 3, y // 2).random()
        if r < 0.022:
            return C("3a3430")
        if r < 0.06:
            return shade(BIRCH[2], 0.9)
        return BIRCH[0] if x % 9 < 3 else BIRCH[1]
    return tex


def elf_house(spec, seed):
    """An elf house: walls of pale birch boards framed in living wood that
    curls at the corners, a steep roof of overlapping leaf scales seen from
    above, its ridge rising into a carved curl at the front, round-topped
    windows of pale green glass, a round door, lanterns, vines; a slender
    leaf-roofed spire beside the tall ones."""
    c = Face(W, H)
    ww = spec["w"]
    form = spec["form"]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    storeys = 2 if form in ("hall", "tiers", "crescent") and ww >= 128 else 1
    wall_h = 46 if storeys == 1 else 78
    beam_y = GROUND - wall_h
    k = 1.0 if form == "spire" else 0.85
    half = ww // 2 + 12
    apex = beam_y - (ww // 2) * k
    run = min(int(ww * 0.8), int(apex) - 12)
    colours = ELF_SKINS[spec["roof"]]
    face_tex = birch_skin(seed)
    ground_shadow(c, x0 - 12, x1 + 12)
    if form == "spire":
        round_tower(c, x1 + 6, GROUND, 16, wall_h + 60, ramp("f0ece0", "d8d2c4", "a8a294"), colours, seed, flag=False, cone=60)
    wall(c, x0, x1, beam_y, GROUND - 1, face_tex)
    # Living wood: the frame grows, so its posts curl out at the foot and
    # lean in a little at the top.
    for x in (x0, x1 - 5):
        c.fill("rect", (x, beam_y, x + 5, GROUND - 1), LIVING[1])
        c.fill("rect", (x, beam_y, x + 1, GROUND - 1), LIVING[0])
        c.fill("rect", (x + 5, beam_y, x + 5, GROUND - 1), LIVING[2])
        foot = -1 if x == x0 else 1
        c.fill("poly", [(x + (0 if foot < 0 else 5), GROUND - 10), (x + foot * 8 + 2, GROUND - 1), (x + 3, GROUND - 1)], LIVING[1])
    c.fill("rect", (x0 - 2, beam_y, x1 + 2, beam_y + 4), LIVING[1])
    c.fill("rect", (x0 - 2, beam_y, x1 + 2, beam_y), LIVING[0])
    if storeys == 2:
        c.fill("rect", (x0, beam_y + 36, x1, beam_y + 39), LIVING[1])
    roof = Roof(apex, half, k, run)
    draw_roof(c, roof, skin("leaf", colours, seed), [shade(colours[0], 0.9), colours[2], shade(colours[2], 0.8)], LIVING, curl=6)
    gable(c, roof, x0, x1, beam_y, face_tex)
    gy = int((apex + beam_y) / 2) - 2
    window(c, CX - 7, gy - 6, 14, 18, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=False)
    bargeboards(c, roof, LIVING, 4)
    # Vines trailing from the bargeboards' ends: green, growing from the
    # living wood itself (they were blobs in the roof's colour hanging a
    # few pixels below it, which on a pale roof looked like floating stones).
    vine = [C("2e5a26"), C("3e7a32"), C("5e9a44"), C("7ab050")]
    for side in (-1, 1):
        ex = CX + side * (half - 1)
        # From the underside of the bargeboard's end (a few rows at most:
        # a tower beside the house must not carry the search down it).
        top = int(roof.eave) - 1
        for _ in range(5):
            if not c.img.getpixel((ex, top + 1))[3]:
                break
            top += 1
        rr = _r(seed, side, 77)
        length = 10 + rr.randint(0, 5)
        x = ex
        for kk in range(length):
            y = top + kk
            if kk and kk % 4 == 0:
                x += -side if rr.random() < 0.5 else 0
            c.put(x, y, vine[0] if kk % 3 else vine[1])
            if kk % 3 == 1:
                c.put(x - 1, y, vine[2])
                c.put(x + 1, y, vine[3] if side < 0 else vine[2])
            if kk % 3 == 2 and kk > 2:
                c.put(x + side, y, vine[2])
        c.put(x, top + length, vine[2])
    floor_y = GROUND - 2
    door_cx = door(c, CX - 11, floor_y, 22, 34, wood=LIVING, round_top=True, surround=LIVING[2], step=BIRCH[2])
    for wx in (x0 + 12, x1 - 28):
        window(c, wx, floor_y - 36, 16, 22, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=False)
    if storeys == 2:
        for wx in (x0 + 14, x1 - 28):
            window(c, wx, beam_y + 8, 14, 20, frame=LIVING[2], glass=ELF_GLASS, arched=True, sill=False)
    lantern(c, x0 + 6, beam_y + 10, glow=C("c8fff0"), chain=5)
    lantern(c, x1 - 6, beam_y + 10, glow=C("c8fff0"), chain=5)
    if form in ("roots", "crescent"):
        vines(c, x0 + 2, x1 - 2, beam_y + 6, floor_y, seed, 6)
    c.outline()
    record(1, seed, x0 - 6, x1 + (24 if form == "spire" else 6), run, door_cx)
    return c


# ================================================================== dwarf

DWARF_STONES = [ramp("b4aca0", "8e8678", "625c52"), ramp("a8a4ac", "807c88", "58546a"), ramp("b89e86", "8e7660", "604c3c"),
                ramp("9aa0a4", "72787e", "4e5458")]
DWARF_SLATE = ramp("767a88", "565a68", "3a3e4a")
TURF = ramp("94ba62", "6e9448", "4a7032")
WARM_GLASS = (C("ffe0a0"), C("ffb860"), C("d88838"))


def dwarf_house(spec, seed):
    """A dwarf house: low and broad, walls of big squared stone blocks with
    heavy quoins, a low-pitched roof of dark slate (or living turf) seen
    from above, iron-bound beams, a round iron-studded door in a stone
    arch, small deep windows glowing warm, a stout chimney; the forge ones
    with a great smoking flue, the tower ones narrow and tall."""
    c = Face(W, H)
    ww = spec["w"]
    form = spec["form"]
    stone = DWARF_STONES[spec["stone"]]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    wall_h = 92 if form == "tower" else 52
    beam_y = GROUND - wall_h
    k = 0.55 if form != "tower" else 0.8
    half = ww // 2 + 8
    apex = beam_y - (ww // 2) * k
    run = min(int(ww * (0.7 if form != "tower" else 0.9)), int(apex) - 12)
    roof_colours, kind = (TURF, "turf") if form in ("turf", "hill") else (DWARF_SLATE, "slate")
    face_tex = stone_skin(stone, seed, sparse=False)
    ground_shadow(c, x0 - 8, x1 + 8)
    wall(c, x0, x1, beam_y, GROUND - 1, face_tex)
    quoins(c, x0, x1, beam_y + 2, GROUND - 2, stone)
    c.fill("rect", (x0 - 3, beam_y, x1 + 3, beam_y + 5), DARK_BEAM[1])
    c.fill("rect", (x0 - 3, beam_y, x1 + 3, beam_y), DARK_BEAM[0])
    for bx in range(x0 + 6, x1, 18):
        c.fill("rect", (bx, beam_y + 1, bx + 2, beam_y + 4), IRON)
    roof = Roof(apex, half, k, run)
    draw_roof(c, roof, skin(kind, roof_colours, seed), [shade(stone[0], 0.95), stone[1], stone[2]], DARK_BEAM)
    gable(c, roof, x0, x1, beam_y, face_tex)
    bargeboards(c, roof, DARK_BEAM, 5)
    if kind == "turf":
        # Turf hangs over the edges in tufts, a flower or two in it.
        rr = random.Random(seed)
        for side in (-1, 1):
            for u in range(0, half + 2, 3):
                x = CX + side * u
                y = int(apex + u * k) + 4
                c.fill("rect", (x, y, x + 1, y + rr.randint(1, 3)), TURF[rr.randint(0, 2)])
    smoke = None
    chx = CX + half // 2 - (4 if form != "forge" else 0)
    base = int(roof.top + (chx + 8 - CX) * k + run * 0.6)
    if form == "forge":
        smoke = chimney(c, chx - 4, base, 42, stone, ember=True, w=20)
    else:
        smoke = chimney(c, chx, base, 24, stone, ember=False, w=14)
    # The round door in its stone arch, iron studs, a carved keystone.
    floor_y = GROUND - 1
    dcx = CX if form != "tower" else CX
    for yy in range(floor_y - 44, floor_y):
        for xx in range(dcx - 18, dcx + 18):
            dx, dy = (xx - dcx) / 17.5, (yy - (floor_y - 26)) / 18.0
            if yy < floor_y - 26:
                ring = dx * dx + dy * dy <= 1
            else:
                ring = abs(xx - dcx) < 18
            if ring:
                c.put(xx, yy, stone[0] if (xx + yy // 3) % 7 else shade(stone[0], 0.9))
    door_cx = door(c, dcx - 13, floor_y, 26, 38, wood=ramp("7a5a3a", "5a3e26", "3a2818"), round_top=True, iron=True, surround=stone[2], step=stone[1])
    c.fill("poly", [(dcx - 4, floor_y - 46), (dcx + 4, floor_y - 46), (dcx + 3, floor_y - 38), (dcx - 3, floor_y - 38)], shade(stone[0], 1.1))
    wy = floor_y - 36
    for wx in (x0 + 12, x1 - 26):
        c.fill("rect", (wx - 3, wy - 3, wx + 16, wy + 15), stone[2])
        window(c, wx, wy, 14, 12, frame=DARK_BEAM[2], glass=WARM_GLASS, sill=stone[0])
    if form == "tower":
        for wy2 in (beam_y + 10, beam_y + 40):
            window(c, CX - 6, wy2, 12, 14, frame=DARK_BEAM[2], glass=WARM_GLASS, sill=stone[0])
    if form == "forge":
        c.fill("rect", (x1 - 2, GROUND - 26, x1 + 18, GROUND - 1), stone[1])
        for xx in range(x1 + 1, x1 + 16):
            c.lit(xx, GROUND - 22, C("ff8a30") if xx % 3 else C("ffd060"))
    c.outline()
    record(2, seed, x0 - 4, x1 + (18 if form == "forge" else 4), run, door_cx, smoke)
    return c


DARK_BEAM = ramp("5a4636", "3e2e22", "261a12")
