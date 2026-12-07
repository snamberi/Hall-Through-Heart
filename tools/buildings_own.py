"""Hall Through Heart's buildings, drawn by our own code in the reference
pack's look (.claude/skills/hth-dimraeth-reference): houses with depth
(eaves that overhang and cast a shadow, roofs thick at their edges,
chimneys with a side and a top, doors set into their walls, some open so
you see in), calm walls and roofs (courses and tiles in two or three
tones, no grain), every part edged 1 px in a deep tone of its own
material, never black. Light from the upper left: west roof slopes lit,
east slopes in shade.

Same view and frame as before (tools/generate_houses.py): 256 x 256, the
ground row at 248, the front square to you, the roof seen from above
running back up the screen. Each house keeps its width, door, chimney and
the ground its walls stand on, recorded for scripts/world/house_art.gd.

    python3 tools/buildings_own.py --preview OUT.png [human|elf|dwarf|goblin] [--zoom N]
"""
import math
import os
import random
import sys
import zlib

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from trees_own import Canvas, C, R, darker, bezier, tube, separate  # noqa: E402
import decor_own as D  # noqa: E402
from decor_own import Mat, rect, polym, ell, paint, tint, px, hline, vline, bump, cylinder  # noqa: E402

W = H = 256
GROUND = 248
CX = W // 2


def rnd(*key):
    return random.Random(zlib.crc32(repr(key).encode()))


def mat3(light, mid, dark, out=None):
    """Five tones from three: deep, dark, mid, light, highlight."""
    l, m, d = C(light), C(mid), C(dark)
    deep = darker(d, 0.72)
    hi = tuple(min(255, int(v * 1.1 + 12)) for v in l[:3]) + (255,)
    k = Mat("000000", "000000", "000000", "000000", "000000")
    k.r = [deep, d, m, l, hi]
    k.out = C(out) if out else darker(d, 0.55)
    return k


def lift(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)


# ------------------------------------------------------------------ materials

TIMBER = mat3("7a5236", "5a3a24", "3a2416", out="24160c")
OAK = mat3("b08458", "8a6440", "63452a", out="3a2616")
HSTONE = mat3("aca4c2", "8a82a4", "625a7c", out="3a3450")
GLASS = mat3("bfe8f6", "6aaedc", "3a6aa4", out="22406a")
WARMGLASS = mat3("ffe6a8", "ffc060", "d88830", out="6a3a10")
IRON = D.IRON
GOLD = D.GOLD
ROOFS = {
    "red": (mat3("d8805a", "b65a3c", "84392a", out="4e1e14"), "tile"),
    "orange": (mat3("eeb468", "d68a44", "a85c2c", out="5e3014"), "tile"),
    "slate": (mat3("9aa2b4", "727c90", "4e5668", out="2c3240"), "slate"),
    "thatch": (mat3("e0c07a", "bc9650", "84642e", out="4a3414"), "thatch"),
    "blue": (mat3("84a0d0", "5a76aa", "3a5078", out="1e2c48"), "slate"),
    "green": (mat3("90b070", "6a8a52", "46603a", out="243620"), "tile"),
    "brown": (mat3("b48c66", "8a6644", "5e442c", out="342414"), "tile"),
}
FLOWERS = [D.RED, D.GOLD, D.PURPLE, D.CLOTH]


# ------------------------------------------------------------------ roof

class Roof:
    """A gabled roof from above: its ridge from `top` (the back) down to
    `apex` (the front), each slope `half` wide, falling `k` px per px out
    from the ridge; `run` deep."""

    def __init__(self, cx, apex, half, k, run, shape="gable", curl=0):
        self.cx, self.apex, self.half, self.k, self.run = cx, apex, half, k, run
        self.top = apex - run
        self.shape, self.curl = shape, curl

    def fall(self, u):
        """How far the roof's edge has fallen `u` px out from the ridge."""
        if self.shape == "dome":
            t = np.clip(u / self.half, 0, 1)
            f = self.half * self.k * (1 - np.sqrt(1 - t * t)) * 1.25
        else:
            f = u * self.k
        if self.curl:
            f = f - self.curl * np.clip((u - self.half + 14) / 14.0, 0, 1) ** 2
        return f

    def coords(self, cv):
        u = np.abs(cv.XX - self.cx)
        v = cv.YY - (self.top + self.fall(u))
        return u, v

    def mask(self, cv):
        u, v = self.coords(cv)
        return (u <= self.half) & (v >= 0) & (v <= self.run)

    def front_y(self, x):
        return self.apex + self.fall(abs(x + 0.5 - self.cx))


def draw_roof(cv, roof, mat, kind, seed, fascia=TIMBER, edge=3):
    """Courses run along the ridge (lines of equal distance from it), each
    course's lower, outer edge dark; tiles staggered along them. West slope
    lit, east in shade; the front edge thick, in the fascia's wood."""
    m = roof.mask(cv)
    u, v = roof.coords(cv)
    west = cv.XX < roof.cx
    tone = np.where(west, 3, 2)
    tw, th = {"tile": (8, 10), "slate": (7, 8), "thatch": (9, 0), "leaf": (8, 9), "turf": (10, 0)}[kind]
    course = np.floor(u / tw).astype(int)
    cu = u - course * tw
    lower = cu > tw - 1.3
    tone = np.where(lower, tone - 1, tone)
    if th:
        vv = v + (course % 2) * th / 2
        joint = (vv % th) < 1.0
        tone = np.where(joint & ~lower, tone - 1, tone)
        # The odd tile a tone lighter or darker, picked per tile.
        tile = course * 1000 + np.floor(vv / th).astype(int)
        h = ((course * 73856093) ^ (np.floor(vv / th).astype(int) * 19349663) ^ (seed * 83492791)) % 1000
        tone = np.where((h < 70) & ~lower & ~joint, np.minimum(tone + 1, 4), tone)
        tone = np.where((h > 960) & ~lower & ~joint, tone - 1, tone)
    else:
        # Thatch and turf: soft bundles, a lit streak down each.
        streak = (np.floor(v / 5 + course * 1.7) % 4 == 0) & (cu < 2)
        tone = np.where(streak, np.minimum(tone + 1, 4), tone)
    # The ridge: a cap along the middle.
    cap = u < 2.2
    tone = np.where(cap, np.where(west, 4, 2), tone)
    # Shade under the back edge where the ridge rises out of sight.
    tone = np.clip(tone, 0, 4)
    separate(cv, m, mat[0])
    cv.shaded(m, tone, mat.r, mat.out)
    # The thick front edge: fascia boards under the eave.
    front = m & (v > roof.run - edge)
    cv.rgba[front] = np.where(west[front][:, None], np.array(fascia[2]), np.array(fascia[1]))
    tint(cv, m & (v > roof.run - edge) & (v <= roof.run - edge + 1), fascia[3])
    # The side eaves: a dark line where the slope ends.
    tint(cv, m & (u > roof.half - 1), mat[1])
    return m


def bargeboards(cv, roof, wood=TIMBER, width=4):
    """Heavy boards along the gable's front edge, meeting at the apex."""
    u = np.abs(cv.XX - roof.cx)
    fy = roof.apex + roof.fall(u)
    m = (u <= roof.half) & (cv.YY >= fy - 1) & (cv.YY < fy + width - 1)
    separate(cv, m, wood[0])
    cv.fill(m, wood[2], wood.out)
    tint(cv, m & (cv.YY < fy), wood[3])
    tint(cv, m & (cv.YY >= fy + width - 2), wood[1])
    # A finial at the apex.
    tint(cv, rect(cv, roof.cx - 1, roof.apex - 4, roof.cx + 1, roof.apex + 1), wood[3])
    return m


def eave_shadow(cv, roof, x0, x1, depth=5):
    """The roof's shadow on the gable and wall just under its edge."""
    u = np.abs(cv.XX - roof.cx)
    fy = roof.apex + roof.fall(u)
    m = (cv.XX >= x0) & (cv.XX <= x1) & (cv.YY >= fy) & (cv.YY < fy + depth) & (cv.rgba[..., 3] > 200)
    cv.rgba[m] = (cv.rgba[m].astype(int) * np.array([0.78, 0.76, 0.82, 1])).astype(np.uint8)


# ------------------------------------------------------------------ walls

def plaster(cv, m, mat, seed):
    """Flat plaster with a few soft, large stains low on the wall."""
    cv.fill(m, mat[3], mat.out)
    r = rnd("plaster", seed)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    for _ in range(3):
        cx, cy = r.uniform(xs.min() + 8, xs.max() - 8), r.uniform(ys.min() + (ys.max() - ys.min()) * 0.5, ys.max() - 4)
        tint(cv, m & ell(cv, cx, cy, r.uniform(6, 12), r.uniform(3, 5)), mat[2])


def stone_courses(cv, m, mat, seed, rows=(8, 7), sizes=(12, 22), lip=True):
    """Dressed stone: courses of blocks, each block one of two tones, the
    joints dark, each block lit along its top."""
    cv.fill(m, mat[2], mat.out)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    r = rnd("stone", seed)
    y = ys.max() + 1
    k = 0
    while y > ys.min():
        h = rows[k % len(rows)]
        y0 = max(ys.min(), y - h)
        x = xs.min() - r.randrange(0, sizes[0])
        while x < xs.max():
            w = r.randrange(*sizes)
            blk = m & rect(cv, x + 1, y0 + 1, x + w, y)
            tint(cv, blk, mat[3] if r.random() < 0.35 else mat[2])
            if lip:
                tint(cv, blk & rect(cv, x + 1, y0 + 1, x + w, y0 + 2), mat[4] if r.random() < 0.5 else mat[3])
            tint(cv, m & rect(cv, x, y0, x + 1, y), mat[1])
            x += w
        tint(cv, m & rect(cv, xs.min(), y0, xs.max() + 1, y0 + 1), mat[1])
        y = y0
        k += 1


def planks(cv, m, mat, seed, width=6, vertical=True):
    cv.fill(m, mat[2], mat.out)
    ys, xs = np.nonzero(m)
    if not len(xs):
        return
    r = rnd("planks", seed)
    if vertical:
        for x in range(xs.min(), xs.max() + 1, width):
            tint(cv, m & rect(cv, x, ys.min(), x + width, ys.max() + 1), mat[3] if r.random() < 0.4 else mat[2])
            tint(cv, m & rect(cv, x, ys.min(), x + 1, ys.max() + 1), mat[1])
            tint(cv, m & rect(cv, x + 1, ys.min(), x + 2, ys.max() + 1), mat[4] if r.random() < 0.3 else mat[3])
    else:
        for y in range(ys.min(), ys.max() + 1, width):
            tint(cv, m & rect(cv, xs.min(), y, xs.max() + 1, y + width), mat[3] if r.random() < 0.4 else mat[2])
            tint(cv, m & rect(cv, xs.min(), y + width - 1, xs.max() + 1, y + width), mat[1])
            tint(cv, m & rect(cv, xs.min(), y, xs.max() + 1, y + 1), mat[4] if r.random() < 0.3 else mat[3])


def foundation(cv, x0, x1, h, mat, seed):
    m = rect(cv, x0 - 2, GROUND - h, x1 + 3, GROUND + 1)
    separate(cv, m, mat[0])
    stone_courses(cv, m, mat, seed + 7, rows=(h // 2 + 1, h - h // 2 - 1), sizes=(10, 18))
    hline(cv, x0 - 2, x1 + 3, GROUND - h, mat[4])


def beam(cv, x0, y0, x1, y1, wood=TIMBER):
    m = rect(cv, x0, y0, x1, y1)
    cv.fill(m, wood[2], wood.out)
    if x1 - x0 > y1 - y0:
        hline(cv, x0, x1, y0, wood[3])
        hline(cv, x0, x1, y1 - 1, wood[1])
    else:
        vline(cv, x0, y0, y1, wood[3])
        vline(cv, x1 - 1, y0, y1, wood[1])
    return m


def brace(cv, a, b, wood=TIMBER, w=3):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        x = a[0] + (b[0] - a[0]) * i / max(n - 1, 1)
        y = a[1] + (b[1] - a[1]) * i / max(n - 1, 1)
        for d in range(w):
            px(cv, x + d, y, wood[3] if d == 0 else wood[2] if d < w - 1 else wood[1])


# ------------------------------------------------------------------ openings

def window(cv, x, y, w, h, frame=TIMBER, glass=GLASS, arched=False, shutters=None, box=None, sill=True, lit=False,
           panes=True):
    """A window set into the wall: a frame, the glass lit at its upper
    left, cross bars, a sill that juts out, shutters, a flower box."""
    g = glass if not lit else WARMGLASS
    outer = rect(cv, x - 2, y - 2, x + w + 2, y + h + 2)
    if arched:
        outer = rect(cv, x - 2, y + w / 2, x + w + 2, y + h + 2) | ell(cv, x + w / 2, y + w / 2, w / 2 + 2, w / 2 + 2)
    paint(cv, outer, frame, 2)
    inner = rect(cv, x, y, x + w, y + h)
    if arched:
        inner = rect(cv, x, y + w / 2, x + w, y + h) | ell(cv, x + w / 2, y + w / 2, w / 2, w / 2)
    cv.rgba[inner] = g[2]
    tint(cv, inner & (cv.YY < y + h * 0.45), g[3])
    tint(cv, inner & (cv.XX < x + w * 0.35) & (cv.YY < y + h * 0.75), g[3])
    tint(cv, inner & ell(cv, x + w * 0.28, y + h * 0.25 + (w / 3 if arched else 0), w * 0.16, h * 0.12), g[4])
    tint(cv, inner & (cv.YY >= y + h - 2), g[1])
    if panes:
        tint(cv, inner & (np.abs(cv.XX - (x + w / 2)) < 0.8), frame[2])
        if h > 12:
            tint(cv, inner & (np.abs(cv.YY - (y + h * 0.55)) < 0.8), frame[2])
    if shutters:
        for sx in (x - 2 - w // 2 - 1, x + w + 3):
            s = rect(cv, sx, y - 2, sx + w // 2, y + h + 2)
            paint(cv, s, shutters, 2)
            for yy in range(y, y + h + 1, 3):
                hline(cv, sx + 1, sx + w // 2 - 1, yy, shutters[1])
            vline(cv, sx, y - 2, y + h + 2, shutters[3])
    if sill:
        s = rect(cv, x - 4, y + h + 2, x + w + 4, y + h + 5)
        paint(cv, s, frame, 3)
        hline(cv, x - 4, x + w + 4, y + h + 2, frame[4])
        hline(cv, x - 4, x + w + 4, y + h + 4, frame[1])
    if box:
        b = rect(cv, x - 3, y + h + 5, x + w + 3, y + h + 10)
        paint(cv, b, OAK, 2)
        hline(cv, x - 3, x + w + 3, y + h + 5, OAK[3])
        r = rnd("box", x, y)
        for fx in range(x - 1, x + w + 2, 4):
            bump(cv, fx + 1, y + h + 4, 2.6, 2.2, D.LEAF, sep=False)
        for fx in range(x, x + w + 1, 5):
            mm = r.choice(box)
            bump(cv, fx + 1, y + h + 3, 1.8, 1.6, mm, sep=False)
            px(cv, fx + 1, y + h + 3, mm[4])


def door(cv, cx, floor_y, w, h, wood=OAK, frame=TIMBER, round_top=True, iron=False, step=HSTONE, open_door=False,
         surround=None):
    """A door set into the wall: a heavy frame round it, the leaf of planks
    with iron straps; or standing open, the dark room inside with light on
    its floor and the leaf swung in. A step before it. Returns its middle."""
    x0 = int(cx - w // 2)
    sur = surround or frame
    top = floor_y - h
    outer = rect(cv, x0 - 3, top + (w // 2 if round_top else 0) - 3, x0 + w + 3, floor_y + 1)
    if round_top:
        outer |= ell(cv, cx, top + w / 2, w / 2 + 3, w / 2 + 3) & (cv.YY < top + w / 2 + 1)
    paint(cv, outer, sur, 2)
    tint(cv, outer & (cv.XX < x0), sur[3])
    hole = rect(cv, x0, top + (w // 2 if round_top else 0), x0 + w, floor_y + 1)
    if round_top:
        hole |= ell(cv, cx, top + w / 2, w / 2, w / 2) & (cv.YY < top + w / 2 + 1)
    if open_door:
        cv.rgba[hole] = D.DARKWOOD[0]
        # The room's floor catching the daylight, the leaf turned inward.
        tint(cv, hole & (cv.YY > floor_y - 6) & (cv.XX < cx + 2), D.PALEWOOD[1])
        tint(cv, hole & (cv.YY > floor_y - 3) & (cv.XX < cx + 6), D.PALEWOOD[2])
        tint(cv, hole & (cv.XX >= x0 + w - 5), wood[1])
        tint(cv, hole & (cv.XX >= x0 + w - 5) & (cv.XX < x0 + w - 4), wood[2])
        tint(cv, hole & rect(cv, x0 + 2, top + w // 2, x0 + 7, floor_y - 10), D.DARKWOOD[1])
    else:
        cv.rgba[hole] = wood[2]
        for x in range(x0 + 4, x0 + w, 5):
            tint(cv, hole & rect(cv, x, 0, x + 1, 256), wood[1])
        tint(cv, hole & rect(cv, x0, 0, x0 + 2, 256), wood[3])
        if iron:
            for yy in (top + w // 2 + 4, floor_y - 9):
                tint(cv, hole & rect(cv, x0, yy, x0 + w, yy + 2), IRON[2])
                tint(cv, hole & rect(cv, x0, yy, x0 + w, yy + 1), IRON[3])
        ring = ell(cv, x0 + w - 5, floor_y - h * 0.45, 1.8, 1.8)
        tint(cv, ring & hole, GOLD[3])
    if step is not None:
        s = rect(cv, x0 - 5, floor_y + 1, x0 + w + 5, floor_y + 5)
        paint(cv, s, step, 3)
        hline(cv, x0 - 5, x0 + w + 5, floor_y + 1, step[4])
        hline(cv, x0 - 5, x0 + w + 5, floor_y + 4, step[1])
    return cx


def chimney(cv, x, base_y, height, mat, w=14, ember=False, seed=0):
    """A stone chimney standing on the roof: its front, a darker east
    side, a cap with the dark flue seen from above. Returns where smoke
    leaves it."""
    top = base_y - height
    front = rect(cv, x, top + 4, x + w, base_y)
    separate(cv, front, mat[0])
    stone_courses(cv, front, mat, seed + 31, rows=(5, 4), sizes=(5, 9))
    side = polym(cv, [(x + w, top + 4), (x + w + 4, top + 2), (x + w + 4, base_y - 3), (x + w, base_y)])
    paint(cv, side, mat, 1)
    cap = rect(cv, x - 2, top, x + w + 2, top + 5)
    paint(cv, cap, mat, 3)
    hline(cv, x - 2, x + w + 2, top, mat[4])
    flue = rect(cv, x + 2, top + 1, x + w - 2, top + 3)
    cv.rgba[flue] = D.DARKSTONE[0] if not ember else C("8a2a12")
    return (x + w // 2, top)


def lantern(cv, x, y, chain=4):
    vline(cv, x, y - chain, y, IRON[1])
    cap = polym(cv, [(x - 3, y + 1), (x, y - 1), (x + 3, y + 1)])
    paint(cv, cap, IRON, 2)
    body = rect(cv, x - 2, y + 1, x + 3, y + 7)
    paint(cv, body, IRON, 1)
    tint(cv, rect(cv, x - 1, y + 2, x + 2, y + 6), WARMGLASS[3])
    px(cv, x - 1, y + 2, WARMGLASS[4])


def vines(cv, x0, x1, y0, y1, seed, count=4):
    r = rnd("vines", seed)
    for _ in range(count):
        x = r.randrange(x0, x1)
        ln = r.randrange(int((y1 - y0) * 0.4), int(y1 - y0))
        for t in range(0, ln, 3):
            xx = x + math.sin(t * 0.3 + x) * 2
            bump(cv, xx + r.choice((-2, 2)), y1 - t, 2.4, 2.0, D.LEAF, sep=False)


def ground_shadow(cv, x0, x1, alpha=70):
    m = ell(cv, (x0 + x1) / 2 + 6, GROUND - 1, (x1 - x0) / 2 + 14, 8) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, alpha)


def round_tower(cv, cx, r, height, mat, roof_mat, seed, cone=40, flag=True):
    """A round stone tower with a cone roof."""
    top = GROUND - height
    body = rect(cv, cx - r, top, cx + r, GROUND) | ell(cv, cx, GROUND, r, r * 0.35)
    separate(cv, body, mat[0])
    stone_courses(cv, body, mat, seed + 5, rows=(7, 6), sizes=(8, 14))
    u = (cv.XX - cx) / r
    tint(cv, body & (u > 0.45), mat[1])
    tint(cv, body & (u < -0.55), mat[3])
    for wy in (top + 16, top + 44):
        if wy < GROUND - 30:
            window(cv, cx - 4, wy, 7, 12, frame=mat, arched=True, sill=False, panes=False)
    cone_m = polym(cv, [(cx - r - 5, top + 2), (cx, top - cone), (cx + r + 5, top + 2)]) | ell(cv, cx, top + 2, r + 5, 4)
    separate(cv, cone_m, roof_mat[0])
    uu = (cv.XX - cx)
    tone = np.where(uu < -r * 0.2, 3, np.where(uu < r * 0.35, 2, 1))
    stripe = (np.floor((cv.YY - (top - cone)) / 5) % 2 == 0) & (np.abs(uu) > 1)
    tone = np.where(stripe, np.maximum(tone - 1, 1), tone)
    cv.shaded(cone_m, tone, roof_mat.r, roof_mat.out)
    if flag:
        vline(cv, cx, top - cone - 12, top - cone, IRON[2])
        f = polym(cv, [(cx + 1, top - cone - 12), (cx + 12, top - cone - 9), (cx + 1, top - cone - 6)])
        paint(cv, f, D.RED, 3)


def record(people, seed, x0, x1, run, door_x, smoke=None):
    import generate_houses as G
    G.DOORS[(people, seed)] = door_x
    G.FOOTPRINTS[(people, seed)] = (x0, x1 + 1, int(run * 1.4))
    if smoke:
        G.CHIMNEYS[(people, seed)] = smoke


def finish(cv):
    cv.outline()
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv


# ================================================================== human

def human_house(spec, seed):
    cv = Canvas(W, H, GROUND)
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
    roof_mat, kind = ROOFS[spec["roof"]]
    stone_wall = spec["roof"] in ("slate", "blue") or spec.get("stone")
    p = C(spec["plaster"])
    wallmat = mat3("%02x%02x%02x" % tuple(min(255, int(v * 1.05)) for v in p[:3]), spec["plaster"],
                   "%02x%02x%02x" % tuple(int(v * 0.86) for v in p[:3]))
    shutters = None
    if spec.get("shutters"):
        sc = C(spec["shutters"])
        shutters = mat3("%02x%02x%02x" % tuple(min(255, int(v * 1.18)) for v in sc[:3]), spec["shutters"],
                        "%02x%02x%02x" % tuple(int(v * 0.72) for v in sc[:3]))
    box = FLOWERS if spec.get("box") else None
    ground_shadow(cv, x0 - over, x1 + over)

    if spec.get("lean"):
        lx0, lx1 = x1 - 6, x1 + 30
        shed = rect(cv, lx0, GROUND - 30, lx1, GROUND)
        separate(cv, shed, TIMBER[0])
        planks(cv, shed, OAK, seed, width=6)
        inside = rect(cv, lx0 + 4, GROUND - 24, lx1 - 4, GROUND - 1)
        cv.rgba[inside] = D.DARKWOOD[0]
        for row in range(3):
            for kx in range(4):
                lx, ly = lx0 + 9 + kx * 6 + (row % 2) * 3, GROUND - 5 - row * 6
                bump(cv, lx, ly, 3, 3, D.WOOD, sep=False)
                tint(cv, ell(cv, lx - 0.4, ly - 0.4, 1.6, 1.6), D.PALEWOOD[3])
        lr = polym(cv, [(lx0 - 2, GROUND - 31), (lx1 + 4, GROUND - 31), (lx1 + 4, GROUND - 37), (lx0 - 2, GROUND - 45)])
        paint(cv, lr, roof_mat, 2)
        tint(cv, lr & (cv.YY > GROUND - 34), roof_mat[1])

    # The front wall and the gable above it.
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    u = np.abs(cv.XX - CX)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    if stone_wall:
        separate(cv, front | gab, HSTONE[0])
        stone_courses(cv, front | gab, HSTONE, seed)
    else:
        separate(cv, front | gab, wallmat[0])
        plaster(cv, front | gab, wallmat, seed)
    foundation(cv, x0, x1, 12, HSTONE, seed)
    # The timber frame: corner posts, the beam under the gable, a floor
    # beam between storeys, braces in the corners.
    for xx in (x0, x1 - 4):
        beam(cv, xx, beam_y, xx + 5, GROUND - 12)
    beam(cv, x0, beam_y - 1, x1 + 1, beam_y + 5)
    if storeys == 2:
        beam(cv, x0, beam_y + 34, x1 + 1, beam_y + 39)
    if ww >= 140:
        posts = (CX - 2,) if storeys == 1 else (x0 + ww // 3, x1 - ww // 3 - 3)
        for xx in posts:
            beam(cv, xx, beam_y + 5, xx + 5, GROUND - 12)
    if not stone_wall:
        brace(cv, (x0 + 5, beam_y + 18), (x0 + 18, beam_y + 5))
        brace(cv, (x1 - 20, beam_y + 5), (x1 - 7, beam_y + 18))
    for side in (-1, 1):
        sx = CX + side * (ww // 4) - 2
        t = int(apex + abs(sx + 2 - CX) * k) + 4
        beam(cv, sx, t, sx + 4, beam_y)

    roof = Roof(CX, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed)
    eave_shadow(cv, roof, x0, x1)
    tint(cv, rect(cv, x0, beam_y + 5, x1 + 1, beam_y + 8) & (cv.rgba[..., 3] > 200) & ~gab, wallmat[2] if not stone_wall else HSTONE[1])
    gy = int((apex + beam_y) / 2) - 2
    if storeys == 2 or spec.get("dormer"):
        window(cv, CX - 9, gy - 6, 18, 14)
    else:
        o = ell(cv, CX, gy + 3, 7, 7)
        paint(cv, o, TIMBER, 2)
        g = ell(cv, CX, gy + 3, 5, 5)
        cv.rgba[g] = GLASS[2]
        tint(cv, g & (cv.XX < CX) & (cv.YY < gy + 3), GLASS[3])
        tint(cv, g & (np.abs(cv.XX - CX) < 0.8), TIMBER[2])
    bargeboards(cv, roof)
    smoke = None
    if spec.get("chimney"):
        chx = CX + half // 2 - 4
        base = int(roof.top + (chx + 7 - CX) * k + run * 0.55)
        smoke = chimney(cv, chx, base, 22 + storeys * 6, HSTONE, ember=spec.get("ember", False), seed=seed)
    if spec.get("dormer"):
        dx = CX - half // 2 - 8
        dy = int(roof.top + (half // 2) * k + run * 0.35)
        dm = polym(cv, [(dx - 2, dy + 14), (dx - 2, dy + 2), (dx + 10, dy - 8), (dx + 22, dy + 2), (dx + 22, dy + 14)])
        paint(cv, dm, wallmat, 3)
        window(cv, dx + 4, dy + 2, 12, 10, sill=False)
        dr = polym(cv, [(dx - 5, dy + 4), (dx + 10, dy - 10), (dx + 25, dy + 4), (dx + 25, dy + 1), (dx + 10, dy - 13), (dx - 5, dy + 1)])
        paint(cv, dr, roof_mat, 3)

    floor_y = GROUND - 13
    open_door = bool(spec.get("sign")) or seed % 4 == 1
    if ww < 126 or spec.get("sign"):
        door_cx = door(cv, x0 + 23, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, open_door=open_door)
        window(cv, x1 - 34, floor_y - 32, 22, 18, shutters=shutters, box=box, lit=seed % 3 == 0)
    else:
        door_cx = door(cv, CX, floor_y, 22, 36, round_top=kind != "thatch", iron=stone_wall, open_door=open_door)
        for wx in (x0 + 14, x1 - 33):
            window(cv, wx, floor_y - 32, 20, 18, shutters=shutters, box=box, lit=(wx < CX) and seed % 3 == 0)
    if storeys == 2:
        wy = beam_y + 10
        spots = (x0 + 16, x1 - 34) if ww < 150 else (x0 + 16, CX - 10, x1 - 34)
        for wx in spots:
            window(cv, wx, wy, 20, 16, box=box if wx != CX - 10 else None)
    if spec.get("porch"):
        py = floor_y - 46
        for ppx in (door_cx - 18, door_cx + 16):
            beam(cv, ppx, py, ppx + 3, floor_y + 1)
        pr = polym(cv, [(door_cx - 24, py + 2), (door_cx - 20, py - 10), (door_cx + 22, py - 10), (door_cx + 26, py + 2)])
        separate(cv, pr, roof_mat[0])
        cv.fill(pr, roof_mat[3], roof_mat.out)
        for xx in range(door_cx - 22, door_cx + 26, 6):
            tint(cv, pr & rect(cv, xx, 0, xx + 1, 256), roof_mat[2])
        tint(cv, pr & (cv.YY > py - 1), TIMBER[2])
    if spec.get("sign"):
        sx, sy = x1 - 4, floor_y - 52
        beam(cv, sx, sy, sx + 24, sy + 3)
        for kx in (sx + 7, sx + 19):
            vline(cv, kx, sy + 3, sy + 7, IRON[1])
        board = rect(cv, sx + 4, sy + 7, sx + 23, sy + 23)
        paint(cv, board, D.PALEWOOD, 3)
        hline(cv, sx + 4, sx + 23, sy + 7, D.PALEWOOD[4])
        hline(cv, sx + 4, sx + 23, sy + 22, D.PALEWOOD[1])
        mark = spec["sign"]
        if mark == "inn":
            paint(cv, rect(cv, sx + 9, sy + 11, sx + 16, sy + 19), GOLD, 3, sep=False)
            paint(cv, rect(cv, sx + 16, sy + 12, sx + 19, sy + 16), GOLD, 2, sep=False)
            hline(cv, sx + 9, sx + 16, sy + 11, D.CLOTH[4])
        elif mark == "smith":
            paint(cv, polym(cv, [(sx + 7, sy + 12), (sx + 20, sy + 12), (sx + 18, sy + 15), (sx + 10, sy + 15)]), IRON, 3, sep=False)
            paint(cv, rect(cv, sx + 12, sy + 15, sx + 16, sy + 19), IRON, 2, sep=False)
        else:
            bump(cv, sx + 13.5, sy + 15, 5, 4, D.STRAW, sep=False)
            hline(cv, sx + 11, sx + 17, sy + 13, D.STRAW[4])
    if spec.get("vines"):
        vines(cv, x0 + 4, x1 - 4, beam_y + 8, floor_y, seed, 5)
    lantern(cv, door_cx + 17, floor_y - 40)
    if spec.get("tower"):
        # A round stair tower at the front corner, standing before the eave.
        round_tower(cv, x0 - 4, 18, wall_h + 52, HSTONE, roof_mat, seed, cone=46)
    finish(cv)
    record(0, seed, x0 - (24 if spec.get("tower") else 0), x1 + (30 if spec.get("lean") else 0), run, door_cx, smoke)
    return cv


# ==================================================================== elf

ELF_ROOFS = [mat3("a8d898", "6aaa6a", "3e7450", out="1e3a28"), mat3("9ad8d0", "58aaa4", "327472", out="183a3a"),
             mat3("dce4ec", "a4b0c4", "6a7890", out="343c50"), mat3("f0c870", "c8963e", "8a5a22", out="4a2e10"),
             mat3("c4dc84", "88ac4e", "52722c", out="2a3c16")]
BIRCH = mat3("f6f2e8", "e0dace", "b4ae9e", out="6a6458")
LIVING = mat3("b0926a", "86684a", "5a4430", out="33261a")
ELF_GLASS = mat3("e4fff8", "a8ecdc", "62b8b0", out="2a5a58")


def birch(cv, m, seed):
    """Upright pale birch boards, a few short dark bark marks on them."""
    planks(cv, m, BIRCH, seed, width=8)
    r = rnd("birch", seed)
    ys, xs = np.nonzero(m)
    for _ in range(len(xs) // 260):
        x, y = r.randrange(xs.min(), xs.max()), r.randrange(ys.min(), ys.max())
        if m[y, x] and (x - xs.min()) % 8 > 2:
            hline(cv, x, x + 3, y, BIRCH[1] if r.random() < 0.6 else C("6a645a"))


def elf_house(spec, seed):
    cv = Canvas(W, H, GROUND)
    ww = spec["w"]
    form = spec["form"]
    x0, x1 = CX - ww // 2, CX + ww // 2 - 1
    storeys = 2 if form in ("hall", "tiers", "crescent") and ww >= 128 else 1
    wall_h = 46 if storeys == 1 else 78
    beam_y = GROUND - wall_h
    k = 1.0 if form == "spire" else 0.85
    half = ww // 2 + 12
    shape = "dome" if form == "dome" else "gable"
    curl = 10 if form in ("crescent", "hall") else 6
    tmp = Roof(CX, 0, half, k, 0, shape, curl)
    apex = beam_y - float(tmp.fall(ww / 2))
    run = min(int(ww * 0.8), int(apex) - 12)
    roof_mat = ELF_ROOFS[spec["roof"]]
    ground_shadow(cv, x0 - 12, x1 + 12)
    if form == "spire":
        round_tower(cv, x1 + 6, 16, wall_h + 60, BIRCH, roof_mat, seed, cone=60, flag=False)
    roof = Roof(CX, apex, half, k, run, shape, curl)
    u = np.abs(cv.XX - CX)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + roof.fall(u)) & (cv.YY < beam_y)
    separate(cv, front | gab, BIRCH[0])
    birch(cv, front | gab, seed)
    # Living wood: corner posts that flare into roots at the foot.
    for xx, side in ((x0, -1), (x1 - 5, 1)):
        beam(cv, xx, beam_y, xx + 6, GROUND, LIVING)
        foot = polym(cv, [(xx + (0 if side < 0 else 6), GROUND - 12), (xx + 3 + side * 10, GROUND), (xx + 3, GROUND)])
        paint(cv, foot, LIVING, 2)
    beam(cv, x0 - 2, beam_y, x1 + 3, beam_y + 5, LIVING)
    if storeys == 2:
        beam(cv, x0, beam_y + 36, x1 + 1, beam_y + 40, LIVING)
        if form == "tiers":
            # A skirt of leaf scales between the storeys.
            sk = polym(cv, [(x0 - 8, beam_y + 46), (x0 - 2, beam_y + 34), (x1 + 3, beam_y + 34), (x1 + 9, beam_y + 46)])
            separate(cv, sk, roof_mat[0])
            cv.fill(sk, roof_mat[2], roof_mat.out)
            for xx in range(x0 - 6, x1 + 8, 7):
                tint(cv, sk & ell(cv, xx + 3.5, beam_y + 44, 3.5, 3) , roof_mat[3])
                tint(cv, sk & ell(cv, xx + 3.5, beam_y + 45.5, 3.5, 1) & (cv.YY > beam_y + 45), roof_mat[1])
    draw_roof(cv, roof, roof_mat, "leaf", seed, fascia=LIVING)
    # Leaf scales: round lower edges along each course.
    rm = roof.mask(cv)
    uu, vv = roof.coords(cv)
    scal = rm & (((vv + (np.floor(uu / 8) % 2) * 4.5) % 9) > 7.6) & (uu > 2.5)
    tint(cv, scal & (cv.XX < CX), roof_mat[2])
    tint(cv, scal & (cv.XX >= CX), roof_mat[1])
    eave_shadow(cv, roof, x0, x1)
    gy = int((apex + beam_y) / 2) - 2
    window(cv, CX - 7, gy - 8, 14, 18, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False, panes=False)
    bargeboards(cv, roof, LIVING, 4)
    # A carved curl at the ridge's front end.
    curlm = ell(cv, CX, apex - 5, 4, 4) & ~ell(cv, CX + 1, apex - 5, 2, 2)
    paint(cv, curlm, LIVING, 3)
    floor_y = GROUND - 2
    door_cx = door(cv, CX, floor_y, 22, 34, wood=LIVING, frame=LIVING, round_top=True, step=BIRCH, open_door=seed % 3 == 1)
    for wx in (x0 + 12, x1 - 28):
        window(cv, wx, floor_y - 38, 16, 22, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False)
    if storeys == 2:
        for wx in (x0 + 14, x1 - 28):
            window(cv, wx, beam_y + 8, 14, 20, frame=LIVING, glass=ELF_GLASS, arched=True, sill=False)
    for lx in (x0 + 6, x1 - 6):
        lantern(cv, lx, beam_y + 10, chain=5)
        tint(cv, rect(cv, lx - 1, beam_y + 12, lx + 2, beam_y + 16), ELF_GLASS[3])
    if form in ("roots", "crescent"):
        vines(cv, x0 + 4, x1 - 4, beam_y + 8, floor_y, seed, 6)
    if form == "roots":
        # Raised on its own roots: great roots arching out at both corners.
        for side in (-1, 1):
            xx = x0 + 2 if side < 0 else x1 - 2
            path = bezier([(xx, GROUND - 30), (xx + side * 14, GROUND - 14), (xx + side * 20, GROUND)], 24)
            tube(cv, path, 8, 4, LIVING.r, LIVING.out)
    finish(cv)
    record(1, seed, x0 - 6, x1 + (24 if form == "spire" else 6), run, door_cx)
    return cv


# ================================================================== dwarf

DWARF_STONES = [mat3("b4aca0", "8e8678", "625c52", out="38342c"), mat3("a8a4ac", "807c88", "58546a", out="302e3c"),
                mat3("b89e86", "8e7660", "604c3c", out="3a2c20"), mat3("9aa0a4", "72787e", "4e5458", out="2c3034")]
DSLATE = mat3("767a88", "565a68", "3a3e4a", out="22242c")
TURF = mat3("94ba62", "6e9448", "4a7032", out="263a1a")
DBEAM = mat3("5a4636", "3e2e22", "261a12", out="1a120a")


def dwarf_house(spec, seed):
    cv = Canvas(W, H, GROUND)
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
    roof_mat, kind = (TURF, "turf") if form in ("turf", "hill") else (DSLATE, "slate")
    ground_shadow(cv, x0 - 8, x1 + 8)
    u = np.abs(cv.XX - CX)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, stone[0])
    stone_courses(cv, front | gab, stone, seed, rows=(10, 9), sizes=(14, 26))
    # Heavy quoins at the corners.
    for xx in (x0, x1 - 7):
        for k2, yy in enumerate(range(GROUND - 10, beam_y, -10)):
            w = 8 if k2 % 2 else 11
            qx = xx if xx == x0 else xx - (w - 8)
            q = rect(cv, qx, yy - 9, qx + w, yy)
            paint(cv, q, stone, 3)
            hline(cv, qx, qx + w, yy - 9, stone[4])
            hline(cv, qx, qx + w, yy - 1, stone[1])
    beam(cv, x0 - 3, beam_y, x1 + 4, beam_y + 6, DBEAM)
    for bx in range(x0 + 6, x1, 18):
        paint(cv, rect(cv, bx, beam_y + 1, bx + 3, beam_y + 5), IRON, 3, sep=False)
    roof = Roof(CX, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed, fascia=DBEAM, edge=4)
    eave_shadow(cv, roof, x0, x1)
    bargeboards(cv, roof, DBEAM, 5)
    if kind == "turf":
        r = rnd("turf", seed)
        for side in (-1, 1):
            for uu in range(0, half, 3):
                x = CX + side * uu
                y = int(apex + uu * k) + 4
                vline(cv, x, y, y + r.randint(1, 4), TURF[r.randint(1, 3)])
        for _ in range(5):
            uu, vv = r.uniform(8, half - 8), r.uniform(6, run - 10)
            x = CX + r.choice((-1, 1)) * uu
            y = roof.top + uu * k + vv
            bump(cv, x, y, 1.8, 1.6, r.choice((D.GOLD, D.CLOTH, D.PURPLE)), sep=False)
    chx = CX + half // 2 - (4 if form != "forge" else 0)
    base = int(roof.top + (chx + 8 - CX) * k + run * 0.6)
    if form == "forge":
        smoke = chimney(cv, chx - 4, base, 42, stone, w=20, ember=True, seed=seed)
    else:
        smoke = chimney(cv, chx, base, 24, stone, w=14, seed=seed)
    floor_y = GROUND - 1
    # The round door in a deep stone arch, a carved keystone above.
    arch = (rect(cv, CX - 19, floor_y - 26, CX + 19, floor_y + 1) | ell(cv, CX, floor_y - 26, 19, 19)) & (cv.YY <= floor_y)
    paint(cv, arch, stone, 1)
    for a in range(0, 181, 30):
        t = math.radians(180 + a)
        hline(cv, CX + 17 * math.cos(t), CX + 17 * math.cos(t) + 2, floor_y - 26 + 17 * math.sin(t), stone[3])
    door_cx = door(cv, CX, floor_y, 26, 38, wood=D.WOOD, frame=DBEAM, round_top=True, iron=True, step=stone,
                   open_door=seed % 4 == 2)
    ks = polym(cv, [(CX - 5, floor_y - 48), (CX + 5, floor_y - 48), (CX + 3, floor_y - 40), (CX - 3, floor_y - 40)])
    paint(cv, ks, stone, 4)
    vline(cv, CX, floor_y - 47, floor_y - 42, D.GLOW[3])
    wy = floor_y - 36
    for wx in (x0 + 14, x1 - 28):
        recess = rect(cv, wx - 4, wy - 4, wx + 18, wy + 16)
        paint(cv, recess, stone, 1)
        window(cv, wx, wy, 14, 12, frame=DBEAM, lit=True)
    if form == "tower":
        for wy2 in (beam_y + 10, beam_y + 40):
            window(cv, CX - 6, wy2, 12, 14, frame=DBEAM, lit=True)
    if form == "forge":
        fg = rect(cv, x1 - 2, GROUND - 26, x1 + 18, GROUND)
        separate(cv, fg, stone[0])
        stone_courses(cv, fg, stone, seed + 3, rows=(7, 6), sizes=(6, 10))
        mouth = rect(cv, x1 + 2, GROUND - 20, x1 + 15, GROUND - 6)
        cv.rgba[mouth] = C("3a140c")
        tint(cv, mouth & (cv.YY > GROUND - 10), C("e0682a"))
        tint(cv, mouth & (cv.YY > GROUND - 8), C("ffc050"))
    if form == "hill":
        # Dug into the hill: earth and grass banked against both sides.
        for side in (-1, 1):
            xx = x0 if side < 0 else x1
            mound = polym(cv, [(xx - side * 16, GROUND), (xx - side * 12, GROUND - 34), (xx - side * 2, GROUND - 40),
                               (xx + side * 10, GROUND - 30), (xx + side * 22, GROUND - 12), (xx + side * 30, GROUND)])
            separate(cv, mound, TURF[0])
            cv.fill(mound, TURF[2], TURF.out)
            tint(cv, mound & (cv.YY < GROUND - 30), TURF[3])
            tint(cv, mound & (cv.YY > GROUND - 10), TURF[1])
            for sx, sy in ((xx + side * 8, GROUND - 14), (xx + side * 18, GROUND - 6)):
                bump(cv, sx, sy, 3.4, 2.4, stone, sep=False)
            for gx in range(-12, 24, 5):
                vline(cv, xx + side * gx, GROUND - 34 + abs(gx - 4), GROUND - 31 + abs(gx - 4), TURF[4])
    finish(cv)
    record(2, seed, x0 - 4, x1 + (18 if form == "forge" else 4), run, door_cx, smoke)
    return cv


# ================================================================== goblin

HIDES = [mat3("c0a070", "9a7c52", "6e5636", out="3a2a18"), mat3("948460", "726446", "4e4432", out="2a2418"),
         mat3("aa6a50", "86503c", "5a3426", out="34180e")]


def _hide_panels(cv, m, seed, cx):
    """One main hide, lit to the left and shaded to the right, with a few
    patches of other hides stitched on."""
    r = rnd("hides", seed)
    main = HIDES[seed % 3]
    ys, xs = np.nonzero(m)
    w = xs.max() - xs.min()
    tone = np.where(cv.XX < cx - w * 0.2, 3, np.where(cv.XX < cx + w * 0.15, 2, 1))
    cv.shaded(m, tone, main.r, main.out)
    for _ in range(5):
        hm = HIDES[(seed + r.randrange(1, 3)) % 3]
        px0 = r.uniform(xs.min() + 4, xs.max() - 18)
        py0 = r.uniform(ys.min() + (ys.max() - ys.min()) * 0.3, ys.max() - 16)
        pw, ph = r.uniform(10, 18), r.uniform(9, 15)
        patch = m & polym(cv, [(px0, py0 + 2), (px0 + pw, py0), (px0 + pw - 1, py0 + ph), (px0 + 1, py0 + ph + 1)])
        tint(cv, patch, hm[3] if px0 < cx - 10 else hm[2] if px0 < cx + 8 else hm[1])
        edge = patch & ~(np.roll(patch, 1, 0) & np.roll(patch, -1, 0) & np.roll(patch, 1, 1) & np.roll(patch, -1, 1))
        stitch = edge & (((cv.XX + cv.YY).astype(int) % 3) == 0)
        tint(cv, stitch, C("3a2a1a"))
    # Seams running from the top down the tent.
    top = ys.min()
    for dx in (-0.45, 0.45):
        for y in range(top + 4, ys.max(), 2):
            x = cx + dx * (y - top) * (w / max(1, ys.max() - top)) * 0.9
            if m[int(y), int(x)] if 0 <= int(x) < W else False:
                px(cv, x, y, main[0])


def goblin_tent(kind, seed):
    cv = Canvas(W, H, GROUND)
    r = rnd("tent", seed)
    if kind == "cone":
        m = polym(cv, [(CX - 34, GROUND), (CX - 3, GROUND - 92), (CX + 3, GROUND - 92), (CX + 34, GROUND)])
        x0, x1, depth = CX - 34, CX + 34, 40
    elif kind == "ridge":
        m = polym(cv, [(CX - 44, GROUND), (CX - 30, GROUND - 52), (CX + 30, GROUND - 52), (CX + 44, GROUND)])
        x0, x1, depth = CX - 44, CX + 44, 40
    elif kind == "lean":
        m = polym(cv, [(CX - 40, GROUND), (CX - 40, GROUND - 56), (CX + 40, GROUND - 30), (CX + 40, GROUND)])
        x0, x1, depth = CX - 40, CX + 40, 36
    elif kind == "yurt":
        m = (rect(cv, CX - 40, GROUND - 34, CX + 40, GROUND) | (ell(cv, CX, GROUND - 34, 44, 24) & (cv.YY < GROUND - 34)))
        x0, x1, depth = CX - 44, CX + 44, 44
    else:
        m = polym(cv, [(CX - 62, GROUND), (CX - 4, GROUND - 120), (CX + 4, GROUND - 120), (CX + 62, GROUND)])
        x0, x1, depth = CX - 62, CX + 62, 60
    ground_shadow(cv, x0, x1)
    separate(cv, m, HIDES[1][0])
    _hide_panels(cv, m, seed, CX)
    ys, xs = np.nonzero(m)
    # Poles poking out of the top, a flap open on the dark inside.
    top = ys.min()
    if kind in ("cone", "leader"):
        for dx in (-6, 0, 5):
            tube(cv, [(CX + dx * (1 + t / 10), top + 4 - t) for t in range(12)], 2, 2, D.WOOD.r, D.WOOD.out)
    hole_h = 34 if kind != "leader" else 52
    hole = polym(cv, [(CX - hole_h * 0.4, GROUND), (CX, GROUND - hole_h), (CX + hole_h * 0.4, GROUND)])
    cv.rgba[hole & m] = D.DARKWOOD[0]
    tint(cv, hole & m & (cv.YY > GROUND - 6), C("6a2410"))
    flap = polym(cv, [(CX - hole_h * 0.4, GROUND), (CX, GROUND - hole_h), (CX - hole_h * 0.18, GROUND)])
    paint(cv, flap & m, HIDES[0], 3, sep=False)
    # Bones and a skull over the door; stakes and ropes at the corners.
    sk_y = GROUND - hole_h - 8
    bump(cv, CX, sk_y, 5, 4.4, D.BONE)
    for x in (CX - 3, CX + 1):
        tint(cv, rect(cv, x, sk_y - 1, x + 2, sk_y + 1), D.BONE[0])
    for side in (-1, 1):
        xx = (x0 if side < 0 else x1) + side * 8
        vline(cv, xx, GROUND - 6, GROUND, D.WOOD[1])
        n = 12
        for t in range(n):
            px(cv, xx - side * t * 0.8, GROUND - 6 - t * 1.6, D.CLOTH[1])
    if kind == "leader":
        for side in (-1, 1):
            xx = CX + side * 70
            vline(cv, xx, GROUND - 44, GROUND, D.WOOD[1])
            f = polym(cv, [(xx, GROUND - 44), (xx + side * 10, GROUND - 40), (xx, GROUND - 36)])
            paint(cv, f, D.RED, 2)
        vline(cv, CX, top - 24, top, D.WOOD[1])
        f = polym(cv, [(CX + 1, top - 24), (CX + 16, top - 20), (CX + 1, top - 15)])
        paint(cv, f, D.GREEN, 3)
    finish(cv)
    record(3, seed, x0, x1, depth, CX)
    return cv


GOBLIN = ["cone", "ridge", "lean", "yurt", "leader"]


# ================================================================== structures
# assets/sprites/structures.png (tools/generate_structures.py): 256 x 256,
# the same view and ground row as the houses. Each keeps the ground it
# covers and its door (scripts/world/structure_art.gd).

STRUCTURE_GROUND = {
    # left, width, depth rows, door (from the frame's middle)
    "stall": (-78, 156, 37, 0), "smithy": (-64, 150, 44, 36), "pavilion": (-74, 148, 51, 0),
    "watchtower": (-42, 84, 43, 0), "mausoleum": (-68, 135, 65, 0), "crypt": (-48, 130, 37, 0),
    "shrine": (-64, 127, 51, 0), "barn": (-94, 163, 78, 0),
}
STRIPE = mat3("f2e8d4", "d8ccb4", "aa9c84", out="5a4e3c")


def s_record(kind):
    import generate_structures as G
    left, width, rows, dr = STRUCTURE_GROUND[kind]
    G.FOOTPRINTS[kind] = (CX + left, CX + left + width, 2 * (rows - 2))
    G.DOORS[kind] = CX + dr


def gable_house(cv, x0, x1, wall_h, roof_mat, kind, seed, k=0.78, over=10, wall="stone", wallmat=HSTONE, run=None,
                fascia=TIMBER):
    """The shell shared by houses and structures: a front wall and gable,
    the roof from above. Returns the roof and the wall's top row."""
    ww = x1 - x0 + 1
    cx = (x0 + x1 + 1) / 2
    beam_y = GROUND - wall_h
    half = ww / 2 + over
    apex = beam_y - (ww / 2) * k
    run = run or min(int(ww * 0.8), int(apex) - 10)
    u = np.abs(cv.XX - cx)
    front = rect(cv, x0, beam_y, x1 + 1, GROUND)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, wallmat[0])
    if wall == "stone":
        stone_courses(cv, front | gab, wallmat, seed)
    elif wall == "planks":
        planks(cv, front | gab, wallmat, seed, width=7)
    else:
        plaster(cv, front | gab, wallmat, seed)
    roof = Roof(cx, apex, half, k, run)
    draw_roof(cv, roof, roof_mat, kind, seed, fascia=fascia)
    eave_shadow(cv, roof, x0, x1)
    return roof, beam_y


def awning(cv, x0, x1, y0, y1, a, b, scallop=True):
    """A striped cloth awning seen from above and in front, scalloped hem."""
    m = polym(cv, [(x0 + 4, y0), (x1 - 4, y0), (x1, y1), (x0, y1)])
    separate(cv, m, a[0])
    w = 10
    stripe = (np.floor((cv.XX - x0) / w) % 2 == 0)
    cv.fill(m, a[2], a.out)
    tint(cv, m & stripe, b[3])
    tint(cv, m & ~stripe & (cv.XX < (x0 + x1) / 2), a[3])
    tint(cv, m & (cv.YY < y0 + 2), a[4])
    if scallop:
        for x in range(int(x0), int(x1), w):
            hem = ell(cv, x + w / 2, y1, w / 2, 3) & (cv.YY >= y1)
            cv.fill(hem, (b if (x - x0) // w % 2 == 0 else a)[2], a.out)


def stall():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 48, CX + 48
    ground_shadow(cv, x0 - 20, x1 + 20)
    for x in (x0 + 2, x1 - 6):
        beam(cv, x, GROUND - 98, x + 5, GROUND, OAK)
    counter = D.box(cv, x0 - 2, x1 + 2, GROUND - 40, 9, 31, OAK, seams=3)
    _ = counter
    r = rnd("stall")
    for k, x in enumerate(range(x0 + 4, x1 - 4, 9)):
        mm = [D.RED, D.GOLD, D.GREEN, D.PURPLE, D.CLAY][k % 5]
        for j in range(3):
            bump(cv, x + 4 + (j % 2) * 3, GROUND - 38 - j * 2, 3.4, 2.8, mm, sep=False)
    awning(cv, x0 - 14, x1 + 14, GROUND - 120, GROUND - 92, D.RED, STRIPE)
    sign = rect(cv, x1 + 8, GROUND - 82, x1 + 22, GROUND - 66)
    vline(cv, x1 + 10, GROUND - 92, GROUND - 82, IRON[1])
    vline(cv, x1 + 20, GROUND - 92, GROUND - 82, IRON[1])
    paint(cv, sign, D.PALEWOOD, 3)
    bump(cv, x1 + 15, GROUND - 74, 3, 3, D.RED, sep=False)
    for cx_, mat in ((x0 - 22, None), (x1 + 22, None)):
        _ = mat
    D.box(cv, x0 - 30, x0 - 12, GROUND - 16, 4, 12, D.WOOD, seams=1)
    D.box(cv, x0 - 26, x0 - 14, GROUND - 28, 3, 9, D.WOOD)
    cylinder(cv, x1 + 22, GROUND - 20, GROUND - 2, 8, 3, D.WOOD, hoops=(GROUND - 16, GROUND - 6))
    finish(cv)
    s_record("stall")
    return cv


def smithy():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 64, CX + 62
    ground_shadow(cv, x0, x1 + 22)
    roof_mat = ROOFS["slate"][0]
    roof, beam_y = gable_house(cv, x0, x1, 62, roof_mat, "slate", 41, k=0.55)
    # Open on the left: the forge's glow inside, the hearth, bellows.
    hole = rect(cv, x0 + 8, beam_y + 10, x0 + 84, GROUND - 4)
    cv.rgba[hole] = D.DARKSTONE[1]
    tint(cv, hole & (cv.YY > GROUND - 14), C("3e3430"))
    forge = rect(cv, x0 + 14, GROUND - 26, x0 + 50, GROUND - 4)
    paint(cv, forge, HSTONE, 2)
    tint(cv, rect(cv, x0 + 18, GROUND - 22, x0 + 46, GROUND - 14), C("6a1e0e"))
    tint(cv, rect(cv, x0 + 20, GROUND - 20, x0 + 44, GROUND - 16), C("e0682a"))
    tint(cv, rect(cv, x0 + 24, GROUND - 19, x0 + 40, GROUND - 17), C("ffc050"))
    D.anvil(cv) if False else None
    an = polym(cv, [(x0 + 56, GROUND - 22), (x0 + 78, GROUND - 22), (x0 + 76, GROUND - 17), (x0 + 60, GROUND - 17)])
    paint(cv, an, IRON, 3)
    paint(cv, rect(cv, x0 + 63, GROUND - 17, x0 + 72, GROUND - 4), D.WOOD, 2)
    for x in (x0 + 8, x0 + 82):
        beam(cv, x - 3, beam_y + 4, x + 2, GROUND, TIMBER)
    beam(cv, x0, beam_y + 4, x0 + 86, beam_y + 10, TIMBER)
    for k2, x in enumerate(range(x0 + 20, x0 + 78, 10)):
        vline(cv, x, beam_y + 10, beam_y + 22, IRON[1])
        paint(cv, rect(cv, x - 1, beam_y + 22, x + 2, beam_y + 26), IRON, 3, sep=False)
    dcx = door(cv, CX + 36, GROUND - 2, 22, 36, iron=True, open_door=True)
    window(cv, x1 - 22, GROUND - 40, 12, 12, lit=True)
    smoke = chimney(cv, int(CX + 20), int(roof.top + 40), 34, HSTONE, w=16, ember=True, seed=4)
    _ = smoke, dcx
    cylinder(cv, x1 + 14, GROUND - 22, GROUND - 2, 8, 3, D.WOOD, top_mat=D.WATER, hoops=(GROUND - 18, GROUND - 7))
    bargeboards(cv, roof, TIMBER)
    finish(cv)
    s_record("smithy")
    return cv


def pavilion():
    cv = Canvas(W, H, GROUND)
    r = 72
    ground_shadow(cv, CX - r, CX + r)
    body = rect(cv, CX - r + 6, GROUND - 60, CX + r - 6, GROUND) | ell(cv, CX, GROUND, r - 6, 8)
    separate(cv, body, D.RED[0])
    cv.fill(body, STRIPE[3], STRIPE.out)
    stripe = np.floor((cv.XX - CX + r) / 12) % 2 == 0
    tint(cv, body & stripe, D.RED[2])
    tint(cv, body & (cv.XX > CX + r * 0.45), STRIPE[2])
    tint(cv, body & stripe & (cv.XX > CX + r * 0.45), D.RED[1])
    tint(cv, body & stripe & (cv.XX < CX - r * 0.45), D.RED[3])
    cone = polym(cv, [(CX - r, GROUND - 58), (CX - 4, GROUND - 138), (CX + 4, GROUND - 138), (CX + r, GROUND - 58)]) | \
        ell(cv, CX, GROUND - 58, r, 10)
    separate(cv, cone, D.RED[0])
    cv.fill(cone, STRIPE[3], STRIPE.out)
    ang = np.arctan2(cv.XX - CX, (cv.YY - (GROUND - 140)))
    seg = np.floor(ang / 0.16) % 2 == 0
    tint(cv, cone & seg, D.RED[2])
    tint(cv, cone & (cv.XX > CX + 20), STRIPE[2])
    tint(cv, cone & seg & (cv.XX > CX + 20), D.RED[1])
    for x in range(CX - r + 4, CX + r - 4, 12):
        hem = ell(cv, x + 6, GROUND - 52, 6, 4) & (cv.YY > GROUND - 52)
        cv.fill(hem, D.GOLD[3] if (x // 12) % 2 else D.BLUE[2], D.GOLD.out)
    door_m = polym(cv, [(CX - 14, GROUND), (CX - 14, GROUND - 30), (CX, GROUND - 42), (CX + 14, GROUND - 30), (CX + 14, GROUND)])
    cv.rgba[door_m] = D.DARKWOOD[0]
    tint(cv, door_m & (cv.YY > GROUND - 5), C("6a4a2a"))
    paint(cv, rect(cv, CX - 18, GROUND - 52, CX + 18, GROUND - 44), D.BLUE, 2)
    for x in range(CX - 14, CX + 16, 7):
        bump(cv, x, GROUND - 48, 1.6, 1.6, D.GOLD, sep=False)
    vline(cv, CX, GROUND - 158, GROUND - 136, IRON[2])
    f = polym(cv, [(CX + 1, GROUND - 158), (CX + 22, GROUND - 153), (CX + 1, GROUND - 147)])
    paint(cv, f, D.RED, 3)
    bump(cv, CX, GROUND - 138, 3, 3, D.GOLD)
    for side in (-1, 1):
        for t in range(18):
            px(cv, CX + side * (r - 2 + t * 0.6), GROUND - 56 + t * 3.0, D.CLOTH[1])
    finish(cv)
    s_record("pavilion")
    return cv


def watchtower():
    cv = Canvas(W, H, GROUND)
    r = 34
    ground_shadow(cv, CX - r, CX + r)
    top = GROUND - 150
    body = rect(cv, CX - r, top, CX + r, GROUND) | ell(cv, CX, GROUND, r, 8)
    # The broken top: a jagged line across.
    jag = np.interp(cv.XX[0], [CX - r, CX - 20, CX - 6, CX + 4, CX + 14, CX + r], [top, top + 4, top - 6, top + 20, top + 30, top + 44])
    body &= cv.YY >= jag[None, :]
    separate(cv, body, HSTONE[0])
    stone_courses(cv, body, HSTONE, 77, rows=(8, 7), sizes=(9, 16))
    u = (cv.XX - CX) / r
    tint(cv, body & (u > 0.5), HSTONE[1])
    tint(cv, body & (u < -0.6), HSTONE[3])
    # The inside of the broken top: the far wall's dark face.
    inner = ell(cv, CX, top + 12, r - 6, 9) & (cv.YY >= jag[None, :] - 2)
    cv.rgba[inner & body] = D.DARKSTONE[1]
    door_m = (rect(cv, CX - 10, GROUND - 30, CX + 10, GROUND) | ell(cv, CX, GROUND - 30, 10, 10))
    cv.rgba[door_m] = D.DARKSTONE[0]
    for y in range(GROUND - 26, GROUND, 6):
        hline(cv, CX - 6, CX + 6, y, D.WOOD[2])
    for wy in (top + 50, top + 90):
        window(cv, CX - 4, wy, 7, 14, frame=HSTONE, arched=True, sill=False, panes=False, glass=mat3("3a3640", "2e2a34", "1e1c24"))
    vines(cv, CX - r + 4, CX - 4, top + 30, GROUND - 4, 5, 4)
    for x, y in ((CX - r - 10, GROUND - 3), (CX + r + 8, GROUND - 4), (CX + r + 16, GROUND - 2)):
        D.box(cv, x - 5, x + 5, y - 6, 3, 4, HSTONE)
    finish(cv)
    s_record("watchtower")
    return cv


def mausoleum():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 52, CX + 52
    ground_shadow(cv, x0 - 16, x1 + 16)
    stone = PALE = mat3("c8c2b4", "a49e90", "767064", out="3e3a32")
    D.box(cv, x0 - 16, x1 + 16, GROUND - 12, 4, 8, stone, seams=1)
    body = rect(cv, x0, GROUND - 74, x1, GROUND - 12)
    separate(cv, body, stone[0])
    stone_courses(cv, body, stone, 51, rows=(9, 8), sizes=(16, 26))
    # Columns across the front, a pediment above.
    for x in (x0 + 6, x0 + 26, x1 - 32, x1 - 12):
        cylinder(cv, x + 3, GROUND - 72, GROUND - 14, 4, 1.4, stone)
        paint(cv, rect(cv, x - 2, GROUND - 76, x + 9, GROUND - 72), stone, 3)
    roof = Roof(CX, GROUND - 112, 62, 0.5, 60)
    draw_roof(cv, roof, stone, "slate", 3, fascia=stone)
    ped = polym(cv, [(x0 - 8, GROUND - 74), (CX, GROUND - 112 + 4), (x1 + 8, GROUND - 74)])
    paint(cv, ped, stone, 3)
    tint(cv, polym(cv, [(x0 + 6, GROUND - 78), (CX, GROUND - 102), (x1 - 6, GROUND - 78)]), stone[2])
    bump(cv, CX, GROUND - 87, 5, 5, stone)
    tint(cv, ell(cv, CX, GROUND - 87, 2, 2), stone[1])
    paint(cv, rect(cv, x0 - 8, GROUND - 76, x1 + 8, GROUND - 72), stone, 4)
    d = rect(cv, CX - 14, GROUND - 58, CX + 14, GROUND - 12) | ell(cv, CX, GROUND - 58, 14, 10)
    paint(cv, d, stone, 1)
    gate = rect(cv, CX - 11, GROUND - 56, CX + 11, GROUND - 12) | ell(cv, CX, GROUND - 56, 11, 8)
    cv.rgba[gate] = D.DARKSTONE[0]
    for x in range(CX - 10, CX + 11, 4):
        tint(cv, gate & rect(cv, x, 0, x + 1, 256), IRON[2])
    tint(cv, gate & (np.abs(cv.YY - (GROUND - 36)) < 1), IRON[2])
    for x in (x0 - 10, x1 + 10):
        cylinder(cv, x, GROUND - 26, GROUND - 14, 5, 2, stone, open_top=True)
    finish(cv)
    s_record("mausoleum")
    return cv


def crypt():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 48, CX + 48
    ground_shadow(cv, x0, x1 + 34)
    stone = DWARF_STONES[1]
    # A low stone surround over steps that go down into the dark.
    D.box(cv, x0, x1, GROUND - 40, 10, 30, stone, seams=2)
    pit = polym(cv, [(x0 + 18, GROUND - 2), (x0 + 22, GROUND - 30), (x1 - 22, GROUND - 30), (x1 - 18, GROUND - 2)])
    cv.rgba[pit] = D.DARKSTONE[0]
    for k2 in range(5):
        y = GROUND - 28 + k2 * 6
        inset = 22 - k2
        tint(cv, pit & rect(cv, x0 + inset, y, x1 - inset, y + 2), D.DARKSTONE[2 if k2 < 2 else 1])
    arch = polym(cv, [(x0 + 14, GROUND - 38), (x0 + 14, GROUND - 60), (CX, GROUND - 74), (x1 - 14, GROUND - 60), (x1 - 14, GROUND - 38)])
    paint(cv, arch, stone, 2)
    tint(cv, arch & (cv.XX < CX - 20), stone[3])
    inner = polym(cv, [(x0 + 22, GROUND - 38), (x0 + 22, GROUND - 56), (CX, GROUND - 66), (x1 - 22, GROUND - 56), (x1 - 22, GROUND - 38)])
    cv.rgba[inner] = D.DARKSTONE[0]
    bump(cv, CX, GROUND - 68, 4, 3.4, D.BONE)
    # The slab that closed it, leaning on the side.
    slab = polym(cv, [(x1 + 6, GROUND), (x1 + 14, GROUND - 46), (x1 + 34, GROUND - 42), (x1 + 30, GROUND)])
    paint(cv, slab, stone, 2)
    tint(cv, slab & (cv.XX < x1 + 16), stone[3])
    for x, y in ((x0 - 6, GROUND - 3), (x0 + 6, GROUND - 1)):
        bump(cv, x, y, 4, 2.6, stone, sep=False)
    finish(cv)
    s_record("crypt")
    return cv


def shrine():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 54, CX + 54
    ground_shadow(cv, x0 - 10, x1 + 10)
    stone = PALESTONE = mat3("e0dacc", "bcb4a2", "8a8272", out="4a4438")
    D.box(cv, x0 - 10, x1 + 10, GROUND - 14, 4, 10, stone, seams=1)
    # The statue inside, on its block.
    D.box(cv, CX - 12, CX + 12, GROUND - 34, 3, 20, stone)
    fig = polym(cv, [(CX - 8, GROUND - 34), (CX - 6, GROUND - 62), (CX + 6, GROUND - 62), (CX + 8, GROUND - 34)])
    paint(cv, fig, stone, 3)
    tint(cv, fig & (cv.XX > CX + 2), stone[2])
    bump(cv, CX, GROUND - 67, 5, 6, stone)
    for x in (CX - 18, CX + 18):
        cylinder(cv, x, GROUND - 22, GROUND - 16, 2, 1, D.WAX)
    # Red lacquered posts and a green tiled roof.
    posts = (x0, x1 - 6)
    for x in posts:
        beam(cv, x, GROUND - 92, x + 7, GROUND - 14, D.RED)
    roof_mat = mat3("6aa080", "3e7a5e", "28543e", out="12281c")
    roof = Roof(CX, GROUND - 120, 70, 0.62, 60, curl=10)
    draw_roof(cv, roof, roof_mat, "tile", 9, fascia=D.RED)
    bargeboards(cv, roof, D.RED, 4)
    paint(cv, rect(cv, x0 - 4, GROUND - 96, x1 + 4, GROUND - 90), D.RED, 3)
    for x in (x0 + 10, x1 - 12):
        lantern(cv, x, GROUND - 86, chain=6)
    bump(cv, CX, GROUND - 124, 3, 3, D.GOLD)
    finish(cv)
    s_record("shrine")
    return cv


def barn():
    cv = Canvas(W, H, GROUND)
    x0, x1 = CX - 70, CX + 68
    ground_shadow(cv, x0 - 24, x1)
    red = mat3("c0503e", "9a3428", "6a2018", out="3a100a")
    roof_mat = ROOFS["brown"][0]
    roof, beam_y = gable_house(cv, x0, x1, 70, roof_mat, "tile", 61, k=0.72, over=8, wall="planks", wallmat=red)
    # White trim, the big doors with their cross braces, a loft door.
    for x in (x0, x1 - 4):
        beam(cv, x, beam_y, x + 5, GROUND, D.CLOTH)
    dx0, dx1 = CX - 30, CX + 30
    dm = rect(cv, dx0, GROUND - 58, dx1, GROUND)
    paint(cv, dm, red, 3)
    for xa, xb in ((dx0, CX), (CX, dx1)):
        tint(cv, rect(cv, xa, GROUND - 58, xb, GROUND - 55), D.CLOTH[3])
        tint(cv, rect(cv, xa, GROUND - 3, xb, GROUND), D.CLOTH[3])
        tint(cv, rect(cv, xa, GROUND - 58, xa + 3, GROUND), D.CLOTH[3])
        for t in range(56):
            for d in range(3):
                px(cv, xa + 3 + t * (xb - xa - 6) / 56 + d, GROUND - 4 - t, D.CLOTH[3])
                px(cv, xb - 3 - t * (xb - xa - 6) / 56 + d - 2, GROUND - 4 - t, D.CLOTH[2])
    tint(cv, rect(cv, CX - 1, GROUND - 58, CX + 1, GROUND), D.CLOTH[2])
    loft = rect(cv, CX - 10, beam_y - 26, CX + 10, beam_y - 6)
    paint(cv, loft, D.CLOTH, 3)
    tint(cv, rect(cv, CX - 7, beam_y - 23, CX + 7, beam_y - 9), D.DARKWOOD[0])
    for k2 in range(3):
        bump(cv, CX - 3 + k2 * 3, beam_y - 11, 3, 2, D.STRAW, sep=False)
    bargeboards(cv, roof, D.CLOTH, 4)
    for x, y in ((x0 - 16, GROUND - 2), (x0 - 4, GROUND - 2), (x0 - 10, GROUND - 14)):
        D.box(cv, x - 8, x + 8, y - 12, 4, 8, D.STRAW)
        vline(cv, x - 3, y - 8, y, D.WOOD[3])
        vline(cv, x + 3, y - 8, y, D.WOOD[3])
    finish(cv)
    s_record("barn")
    return cv


STRUCTURES = {"stall": stall, "smithy": smithy, "pavilion": pavilion, "watchtower": watchtower,
              "mausoleum": mausoleum, "crypt": crypt, "shrine": shrine, "barn": barn}


# ================================================================== castle
# assets/sprites/castle.png: 512 x 384, the gate's middle on column 256 and
# the ground on row 376 (Prop.create_castle).

CSTONE = mat3("b4b0c0", "8e8a9e", "666278", out="34303e")
CROOF = mat3("6a86c0", "4a64a0", "2e4274", out="18223e")


def merlons(cv, x0, x1, top, mat, step=10, w=6, h=7):
    for x in range(int(x0), int(x1) - w + 1, step):
        m = rect(cv, x, top - h, x + w, top + 1)
        paint(cv, m, mat, 3)
        hline(cv, x, x + w, top - h, mat[4])
        vline(cv, x + w - 1, top - h, top, mat[1])


def wall_block(cv, x0, x1, top, bottom, mat, seed, walk=6):
    """A stretch of curtain wall: its face, the wall-walk seen from above,
    merlons along the front edge."""
    face = rect(cv, x0, top, x1, bottom)
    separate(cv, face, mat[0])
    stone_courses(cv, face, mat, seed, rows=(8, 7), sizes=(12, 22))
    walkm = rect(cv, x0, top - walk, x1, top)
    paint(cv, walkm, mat, 3, sep=False)
    hline(cv, x0, x1, top - walk, mat[1])
    merlons(cv, x0, x1, top, mat)


def castle_tower(cv, cx, r, base, height, seed, cone=56):
    top = base - height
    body = rect(cv, cx - r, top, cx + r, base) | ell(cv, cx, base, r, r * 0.3)
    separate(cv, body, CSTONE[0])
    stone_courses(cv, body, CSTONE, seed, rows=(8, 7), sizes=(8, 14))
    u = (cv.XX - cx) / r
    tint(cv, body & (u > 0.5), CSTONE[1])
    tint(cv, body & (u < -0.6), CSTONE[3])
    # A corbelled ring under the roof.
    ring = rect(cv, cx - r - 3, top, cx + r + 3, top + 7)
    paint(cv, ring, CSTONE, 3)
    for x in range(int(cx - r - 2), int(cx + r + 3), 5):
        vline(cv, x, top + 4, top + 7, CSTONE[1])
    for wy in range(top + 22, base - 30, 36):
        window(cv, cx - 4, wy, 8, 12, frame=CSTONE, arched=True, sill=False, panes=False, lit=(wy // 36) % 2 == 0)
    cm = polym(cv, [(cx - r - 6, top + 1), (cx, top - cone), (cx + r + 6, top + 1)]) | ell(cv, cx, top + 1, r + 6, 4)
    separate(cv, cm, CROOF[0])
    uu = cv.XX - cx
    tone = np.where(uu < -r * 0.25, 3, np.where(uu < r * 0.3, 2, 1))
    rows = (np.floor((cv.YY - (top - cone)) / 6) % 2 == 0) & (np.abs(uu) > 1)
    tone = np.where(rows, np.maximum(tone - 1, 1), tone)
    cv.shaded(cm, tone, CROOF.r, CROOF.out)
    vline(cv, cx, top - cone - 16, top - cone, IRON[2])
    f = polym(cv, [(cx + 1, top - cone - 16), (cx + 16, top - cone - 12), (cx + 1, top - cone - 8)])
    paint(cv, f, D.RED, 3)


def castle():
    cv = Canvas(512, 384, 376)
    G = 376
    m = ell(cv, 262, G, 190, 12) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)
    # Back: the far wall and its two towers.
    for cx in (120, 392):
        castle_tower(cv, cx, 24, 260, 150, 3 + cx, cone=48)
    wall_block(cv, 140, 372, 170, 260, CSTONE, 11)
    # The keep: a tall hall with a slate roof running back, turrets at its corners.
    kx0, kx1 = 196, 316
    roof, beam_y = gable_house(cv, kx0, kx1, 150, CROOF, "slate", 21, k=0.62, over=8, wall="stone", wallmat=CSTONE,
                               run=54, fascia=mat3("5a4a3e", "3e2e22", "261a12"))
    bargeboards(cv, roof, mat3("5a4a3e", "3e2e22", "261a12"), 4)
    for wy in (beam_y + 14, beam_y + 50, beam_y + 86):
        for wx in (kx0 + 18, 250, kx1 - 30):
            window(cv, wx, wy, 12, 18, frame=CSTONE, arched=True, lit=(wx + wy) % 3 == 0, sill=False)
    rose = ell(cv, 256, roof.apex + 30, 8, 8)
    paint(cv, rose, CSTONE, 2)
    tint(cv, ell(cv, 256, roof.apex + 30, 5.5, 5.5), WARMGLASS[3])
    for a in range(0, 180, 45):
        t = math.radians(a)
        for rr in range(-5, 6):
            px(cv, 256 + rr * math.cos(t), roof.apex + 30 + rr * math.sin(t), CSTONE[1])
    chimney(cv, 288, int(roof.top + 50), 28, CSTONE, w=12, seed=2)
    for cx in (kx0 - 2, kx1 + 2):
        castle_tower(cv, cx, 11, beam_y + 120, 150, 7 + cx, cone=34)
    # The courtyard behind the front wall: the wall-walk of the side walls.
    for x0, x1 in ((140, 196), (316, 372)):
        yard = rect(cv, x0, 262, x1, 300)
        paint(cv, yard, D.SOIL, 2, sep=False)
        tint(cv, yard & (cv.YY > 292), D.SOIL[1])
    D.box(cv, 160, 180, 280, 4, 14, D.WOOD, seams=1)
    cylinder(cv, 344, 284, 296, 6, 2, D.WOOD, hoops=(287, 293))
    # Front: the curtain wall and the gatehouse, towers at the corners.
    wall_block(cv, 136, 376, 300, G, CSTONE, 13)
    gh = rect(cv, 220, 268, 292, G)
    separate(cv, gh, CSTONE[0])
    stone_courses(cv, gh, CSTONE, 17, rows=(8, 7), sizes=(10, 18))
    paint(cv, rect(cv, 220, 262, 292, 268), CSTONE, 3, sep=False)
    merlons(cv, 220, 292, 268, CSTONE, step=9)
    arch = rect(cv, 236, 326, 276, G + 1) | ell(cv, 256, 326, 20, 20)
    paint(cv, arch, CSTONE, 1)
    gate = rect(cv, 240, 328, 272, G + 1) | ell(cv, 256, 328, 16, 16)
    cv.rgba[gate] = D.DARKSTONE[0]
    tint(cv, gate & (cv.YY > G - 6), D.SOIL[1])
    for x in range(242, 272, 5):
        tint(cv, gate & rect(cv, x, 0, x + 2, G - 16), IRON[2])
    for y in range(318, G - 16, 7):
        tint(cv, gate & rect(cv, 0, y, 512, y + 2), IRON[2])
    tint(cv, gate & (cv.YY >= G - 18) & (cv.YY < G - 16) & (cv.XX % 5 < 2), IRON[3])
    for x in (226, 280):
        ban = polym(cv, [(x, 282), (x + 10, 282), (x + 10, 312), (x + 5, 318), (x, 312)])
        paint(cv, ban, D.RED, 2)
        tint(cv, ban & (cv.XX < x + 3), D.RED[3])
        bump(cv, x + 5, 296, 2.6, 2.6, D.GOLD, sep=False)
    crest = polym(cv, [(248, 292), (264, 292), (264, 304), (256, 310), (248, 304)])
    paint(cv, crest, D.BLUE, 2)
    tint(cv, polym(cv, [(251, 295), (256, 293), (261, 295), (259, 300), (253, 300)]), D.GOLD[3])
    for wx in (160, 340):
        window(cv, wx, 330, 5, 14, frame=CSTONE, sill=False, panes=False, glass=mat3("3a3640", "2e2a34", "1e1c24"))
    for cx in (118, 394):
        castle_tower(cv, cx, 32, G, 190, 31 + cx, cone=62)
    vines(cv, 140, 200, 320, G - 2, 4, 3)
    vines(cv, 320, 370, 320, G - 2, 8, 3)
    cv.outline()
    return cv


# ================================================================== ruins
# assets/sprites/ruins.png (tools/generate_ruins.py): pieces of the dead
# god in 160 x 144 cells, standing on row 136, centred. Pale warm
# limestone, moss in its cracks, a crimson vein here and there.

LIME = mat3("e6dcc4", "c4b89c", "948870", out="4e4636")
VEIN = mat3("e0607a", "b02a44", "6a1228", out="3a0a14")
MOSS = D.GREEN


def ruin_canvas():
    cv = Canvas(160, 144, 136)
    return cv


def ruin_shadow(cv, half):
    m = ell(cv, 80, 136, half, 5) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)


def crack(cv, pts, mat=LIME, vein=False):
    for a, b in zip(pts, pts[1:]):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for i in range(n):
            x = a[0] + (b[0] - a[0]) * i / max(n - 1, 1)
            y = a[1] + (b[1] - a[1]) * i / max(n - 1, 1)
            if cv.rgba[int(y), int(x), 3] > 200:
                px(cv, x, y, VEIN[2] if vein else mat[1])


def moss_on(cv, x, y, n=3, seed=0):
    r = rnd("moss", x, y, seed)
    for _ in range(n):
        bump(cv, x + r.uniform(-4, 4), y + r.uniform(-1, 2), r.uniform(2, 3.4), r.uniform(1.4, 2.2), MOSS, sep=False)


def colossus_face():
    cv = ruin_canvas()
    ruin_shadow(cv, 62)
    face = ell(cv, 80, 84, 48, 56) & (cv.YY <= 134)
    separate(cv, face, LIME[0])
    tone = np.clip(D.lit_tone(cv, 80, 84, 48, 56, 0.1), 1, 4) if hasattr(D, "lit_tone") else None
    from trees_own import lit_tone
    tone = np.clip(lit_tone(cv, 80, 84, 48, 56, 0.15), 1, 4)
    cv.shaded(face, tone, LIME.r, LIME.out)
    # Sunk in the earth: a lip of soil along its foot.
    soil = ell(cv, 80, 132, 58, 5) & (cv.YY >= 128)
    cv.fill(soil, D.SOIL[2], D.SOIL.out)
    tint(cv, soil & (cv.YY < 131), MOSS[2])
    # Brow, closed eyes, nose, lips: carved in shade.
    for side in (-1, 1):
        ex = 80 + side * 18
        brow = ell(cv, ex, 70, 12, 4) & (cv.YY < 70)
        tint(cv, brow, LIME[1])
        lid = ell(cv, ex, 78, 10, 3) & (cv.YY > 78)
        tint(cv, lid & ~ell(cv, ex, 77, 9, 3), LIME[1])
        hline(cv, ex - 8, ex + 8, 80, LIME[0])
    nose = polym(cv, [(78, 74), (74, 100), (86, 100), (82, 74)])
    tint(cv, nose & (cv.XX > 80), LIME[2])
    hline(cv, 74, 87, 101, LIME[1])
    hline(cv, 70, 91, 112, LIME[1])
    tint(cv, ell(cv, 80, 114, 9, 2) & (cv.YY > 113), LIME[2])
    # The broken circlet on the brow, the empty socket where the heart was.
    circ = ell(cv, 80, 44, 44, 18) & ~ell(cv, 80, 46, 44, 16) & (cv.YY < 48) & face
    tint(cv, circ, D.GOLD[2])
    tint(cv, circ & (cv.XX < 70), D.GOLD[3])
    sock = polym(cv, [(80, 46), (86, 53), (80, 60), (74, 53)])
    paint(cv, sock, VEIN, 1)
    tint(cv, polym(cv, [(80, 49), (83, 53), (80, 57), (77, 53)]), C("2a0610"))
    crack(cv, [(84, 58), (92, 70), (90, 84), (98, 96)], vein=True)
    crack(cv, [(50, 60), (56, 72), (52, 88)])
    for x, y in ((40, 100), (116, 96), (60, 126), (104, 124)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def colossus_hand():
    cv = ruin_canvas()
    ruin_shadow(cv, 64)
    palm = ell(cv, 82, 112, 42, 20) & (cv.YY <= 134)
    from trees_own import lit_tone
    separate(cv, palm, LIME[0])
    cv.shaded(palm, np.clip(lit_tone(cv, 82, 112, 42, 20, 0.1), 1, 4), LIME.r, LIME.out)
    fingers = [((52, 104), (36, 90), 9), ((64, 96), (58, 54), 9), ((80, 94), (80, 44), 10), ((96, 96), (104, 56), 9)]
    for (a, b, w) in fingers:
        path = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 30)]
        tube(cv, path, w, w - 1, LIME.r, LIME.out)
        for t in (0.4, 0.75):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            hline(cv, x - w / 2 + 1, x + w / 2 - 1, y, LIME[1])
    # The snapped finger lying beside it.
    stub = [(112, 98), (116, 92)]
    tube(cv, [(112 + 4 * t, 98 - 6 * t) for t in np.linspace(0, 1, 8)], 9, 9, LIME.r, LIME.out)
    tint(cv, ell(cv, 116, 92, 3.4, 2.4), LIME[1])
    tube(cv, [(124 + 22 * t, 124 - 4 * t) for t in np.linspace(0, 1, 20)], 9, 8, LIME.r, LIME.out)
    tint(cv, ell(cv, 124, 124, 2.4, 3.4), LIME[1])
    _ = stub
    crack(cv, [(70, 106), (78, 116), (74, 126)], vein=True)
    for x, y in ((50, 124), (100, 126), (82, 100)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def pier(cv, x0, x1, top, mat=LIME, seed=0):
    m = rect(cv, x0, top, x1, 136)
    separate(cv, m, mat[0])
    stone_courses(cv, m, mat, seed, rows=(9, 8), sizes=(x1 - x0 + 2, x1 - x0 + 3))
    tint(cv, m & (cv.XX >= x1 - 3), mat[1])
    tint(cv, m & (cv.XX < x0 + 2), mat[3])
    cap = rect(cv, x0 - 3, top - 5, x1 + 3, top)
    paint(cv, cap, mat, 3)
    hline(cv, x0 - 3, x1 + 3, top - 5, mat[4])
    base = rect(cv, x0 - 3, 128, x1 + 3, 136)
    paint(cv, base, mat, 2)


def broken_arch():
    cv = ruin_canvas()
    ruin_shadow(cv, 56)
    pier(cv, 36, 52, 44, seed=1)
    pier(cv, 108, 124, 52, seed=2)
    # The arch: voussoirs from the left pier, broken off past the crown.
    for k in range(9):
        a0 = math.radians(180 + k * 17)
        a1 = math.radians(180 + (k + 1) * 17 - 2)
        cx, cy, r0, r1 = 80, 44, 30, 42
        pts = [(cx + r0 * math.cos(a0), cy + r0 * math.sin(a0)), (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0)),
               (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1)), (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))]
        stone = polym(cv, pts)
        paint(cv, stone, LIME, 3 if k < 4 else 2)
    vines(cv, 50, 92, 14, 60, 3, 3)
    for x, y in ((44, 40), (116, 48)):
        moss_on(cv, x, y)
    cv.outline()
    return cv.image()


def arch_stumps():
    cv = ruin_canvas()
    ruin_shadow(cv, 50)
    pier(cv, 40, 56, 92, seed=3)
    pier(cv, 104, 118, 112, seed=4)
    for x, y in ((48, 88), (110, 108)):
        moss_on(cv, x, y)
    crack(cv, [(46, 96), (50, 110), (47, 124)])
    cv.outline()
    return cv.image()


def column_drum():
    cv = ruin_canvas()
    ruin_shadow(cv, 54)
    body = rect(cv, 34, 108, 120, 134)
    separate(cv, body, LIME[0])
    t = (cv.YY - 121) / 13
    tone = np.where(t < -0.5, 4, np.where(t < 0, 3, np.where(t < 0.6, 2, 1)))
    cv.shaded(body, tone, LIME.r, LIME.out)
    for y in range(110, 134, 5):
        tint(cv, body & (np.abs(cv.YY - y) < 0.6), LIME[1])
    end = ell(cv, 122, 121, 7, 13)
    paint(cv, end, LIME, 3)
    tint(cv, ell(cv, 122, 121, 4, 9), LIME[2])
    for x in range(126, 129):
        px(cv, x, 112, LIME[1])
    crack(cv, [(70, 110), (76, 122), (72, 132)], vein=True)
    moss_on(cv, 50, 132)
    moss_on(cv, 96, 108)
    cv.outline()
    return cv.image()


def fallen_stones():
    cv = ruin_canvas()
    ruin_shadow(cv, 40)
    for x, y, w, h in ((62, 124, 14, 10), (90, 126, 12, 9), (76, 112, 12, 9), (104, 132, 8, 5), (52, 132, 7, 4)):
        D.box(cv, x - w, x + w, y - h, 5, h * 2 - 5, LIME)
    moss_on(cv, 74, 108)
    moss_on(cv, 98, 120)
    cv.outline()
    return cv.image()


RUINS = [colossus_face, colossus_hand, broken_arch, arch_stumps, column_drum, fallen_stones]


# ================================================================== manor
# assets/sprites/manor.png: the House at Saint Lull's, 128 x 128.

def manor_art():
    cv = Canvas(128, 128, 124)
    m = ell(cv, 66, 124, 60, 5) & (cv.rgba[..., 3] == 0)
    cv.rgba[m] = (0, 0, 0, 60)
    white = mat3("f4f0e6", "dcd6c8", "b0a896", out="5e584a")
    slate = ROOFS["slate"][0]
    blue = mat3("6a84c0", "445e98", "2c3e6a", out="182440")
    # Chimneys at both ends, a wide hipped roof, the bell tower in the middle.
    for x in (12, 104):
        c = rect(cv, x, 22, x + 10, 46)
        paint(cv, c, D.CLAY, 2)
        tint(cv, rect(cv, x, 22, x + 3, 46), D.CLAY[3])
        paint(cv, rect(cv, x - 1, 20, x + 11, 24), D.CLAY, 3)
    roof = polym(cv, [(2, 64), (16, 36), (112, 36), (125, 64)])
    separate(cv, roof, slate[0])
    cv.fill(roof, slate[2], slate.out)
    tint(cv, roof & (cv.XX < 40), slate[3])
    for y in range(40, 64, 5):
        tint(cv, roof & (np.abs(cv.YY - y) < 0.6), slate[1])
    tint(cv, roof & (cv.YY > 61), TIMBER[2])
    for x in (30, 92):
        dm = rect(cv, x - 7, 44, x + 7, 58)
        paint(cv, dm, white, 3)
        window(cv, x - 4, 47, 8, 9, frame=white, sill=False, lit=True)
        dr = polym(cv, [(x - 9, 46), (x, 38), (x + 9, 46)])
        paint(cv, dr, slate, 3)
    body = rect(cv, 8, 62, 120, 118)
    separate(cv, body, white[0])
    plaster(cv, body, white, 5)
    for xq in (8, 114):
        for k, y in enumerate(range(112, 62, -7)):
            w = 6 if k % 2 else 8
            q = rect(cv, xq if xq < 60 else xq + 6 - w, y - 6, (xq if xq < 60 else xq + 6 - w) + w, y)
            paint(cv, q, HSTONE, 3)
    paint(cv, rect(cv, 6, 112, 122, 120), HSTONE, 2)
    hline(cv, 6, 122, 112, HSTONE[4])
    for wy in (68, 92):
        for wx in (18, 36, 82, 100):
            window(cv, wx, wy, 10, 13, frame=white, shutters=blue, lit=True, box=FLOWERS if wy == 92 else None)
    # The door under a little pediment, steps before it.
    door(cv, 64, 112, 14, 24, wood=D.RED, frame=white, round_top=True, step=HSTONE)
    ped = polym(cv, [(52, 86), (64, 78), (76, 86)])
    paint(cv, ped, white, 3)
    # The bell tower.
    tw = rect(cv, 52, 14, 76, 62)
    separate(cv, tw, white[0])
    cv.fill(tw, white[3], white.out)
    tint(cv, rect(cv, 72, 14, 76, 62), white[2])
    bell_hole = rect(cv, 57, 18, 71, 32) | ell(cv, 64, 18, 7, 5)
    cv.rgba[bell_hole] = D.DARKWOOD[0]
    bump(cv, 64, 26, 4, 4.4, D.GOLD)
    clock = ell(cv, 64, 44, 6, 6)
    paint(cv, clock, white, 4)
    vline(cv, 64, 40, 45, D.DARKWOOD[1])
    hline(cv, 64, 68, 44, D.DARKWOOD[1])
    cap = polym(cv, [(48, 15), (64, 3), (80, 15)])
    paint(cv, cap, slate, 3)
    tint(cv, cap & (cv.XX > 64), slate[2])
    vline(cv, 64, 1, 4, D.GOLD[3])
    vines(cv, 10, 30, 70, 110, 2, 2)
    cv.outline()
    return cv.image()


# ================================================================== small buildings
# The decor sheet's buildings (64 x 64, foot on row 61) and props.png's
# cave, portal and house: the same buildings drawn small.

def small_house(cv, x0, x1, wall_h, roof_mat, wallmat, seed, k=0.7, wall="plaster", door_w=8):
    ww = x1 - x0
    cx = (x0 + x1) / 2
    beam_y = 61 - wall_h
    half = ww / 2 + 3
    apex = beam_y - (ww / 2) * k
    run = min(int(ww * 0.6), int(apex) - 1)
    u = np.abs(cv.XX - cx)
    front = rect(cv, x0, beam_y, x1, 62)
    gab = (u <= ww / 2) & (cv.YY >= apex + u * k) & (cv.YY < beam_y)
    separate(cv, front | gab, wallmat[0])
    if wall == "stone":
        stone_courses(cv, front | gab, wallmat, seed, rows=(4, 3), sizes=(5, 9))
    elif wall == "planks":
        planks(cv, front | gab, wallmat, seed, width=4)
    else:
        cv.fill(front | gab, wallmat[3], wallmat.out)
    roof = Roof(cx, apex, half, k, run)
    m = roof.mask(cv)
    uu, vv = roof.coords(cv)
    west = cv.XX < cx
    tone = np.where(west, 3, 2)
    tone = np.where((uu % 4) > 2.8, tone - 1, tone)
    tone = np.where(vv > run - 2, 1, tone)
    separate(cv, m, roof_mat[0])
    cv.shaded(m, tone, roof_mat.r, roof_mat.out)
    fy = apex + u * k
    tint(cv, (u <= ww / 2) & (cv.YY >= fy) & (cv.YY < fy + 2) & (cv.rgba[..., 3] > 200) & ~m, wallmat[1])
    return roof, beam_y


def decor_farmhouse(cv):
    D.shadow(cv, 28)
    red = mat3("c0503e", "9a3428", "6a2018", out="3a100a")
    roof, beam_y = small_house(cv, 6, 58, 24, ROOFS["brown"][0], red, 1, wall="planks")
    dm = rect(cv, 22, 44, 42, 62)
    paint(cv, dm, red, 3)
    for xa, xb in ((22, 32), (32, 42)):
        for t in range(16):
            px(cv, xa + 1 + t * (xb - xa - 2) / 16, 60 - t, D.CLOTH[3])
            px(cv, xb - 2 - t * (xb - xa - 2) / 16, 60 - t, D.CLOTH[3])
    hline(cv, 22, 42, 44, D.CLOTH[3])
    loft = rect(cv, 28, beam_y - 10, 36, beam_y - 3)
    paint(cv, loft, D.CLOTH, 3)
    tint(cv, rect(cv, 30, beam_y - 8, 34, beam_y - 4), D.DARKWOOD[0])


def decor_manor(cv):
    D.shadow(cv, 30)
    white = mat3("f4f0e6", "dcd6c8", "b0a896", out="5e584a")
    roof, beam_y = small_house(cv, 2, 62, 26, ROOFS["slate"][0], white, 2, k=0.45)
    for wx in (8, 18, 41, 51):
        for wy in (40, 50):
            w = rect(cv, wx, wy, wx + 5, wy + 6)
            cv.rgba[w] = WARMGLASS[3]
            px(cv, wx, wy, WARMGLASS[4])
    door(cv, 32, 60, 6, 11, wood=D.RED, frame=white, round_top=True, step=None)
    tw = rect(cv, 27, 6, 37, 28)
    paint(cv, tw, white, 3)
    cap = polym(cv, [(25, 7), (32, 0), (39, 7)])
    paint(cv, cap, ROOFS["slate"][0], 3)
    bump(cv, 32, 13, 2, 2.4, D.GOLD, sep=False)


def decor_ruined_tower(cv):
    D.shadow(cv, 20)
    r = 15
    top = 14
    body = rect(cv, 32 - r, top, 32 + r, 61) | ell(cv, 32, 61, r, 3)
    jag = np.interp(cv.XX[0], [32 - r, 26, 31, 36, 42, 32 + r], [top, top + 2, top - 3, top + 9, top + 14, top + 20])
    body &= cv.YY >= jag[None, :]
    separate(cv, body, HSTONE[0])
    stone_courses(cv, body, HSTONE, 5, rows=(4, 3), sizes=(4, 8))
    tint(cv, body & (cv.XX > 40), HSTONE[1])
    d = rect(cv, 28, 50, 36, 62) | ell(cv, 32, 50, 4, 4)
    cv.rgba[d] = D.DARKSTONE[0]
    win = rect(cv, 30, 30, 34, 38)
    cv.rgba[win] = D.DARKSTONE[0]
    vines(cv, 18, 26, 30, 60, 1, 2)
    for x in (12, 52):
        bump(cv, x, 60, 3, 2, HSTONE, sep=False)


def decor_waygate(cv):
    D.shadow(cv, 26)
    stone = mat3("a8b0c4", "7c849c", "545a72", out="2c3044")
    for x in (10, 47):
        D.box(cv, x, x + 7, 10, 3, 48, stone, side=2)
    lintel = rect(cv, 6, 4, 58, 12)
    paint(cv, lintel, stone, 3)
    hline(cv, 6, 58, 4, stone[4])
    inner = rect(cv, 17, 13, 47, 61)
    cv.rgba[inner] = D.PURPLE[1]
    tint(cv, ell(cv, 32, 38, 12, 20), D.PURPLE[2])
    tint(cv, ell(cv, 32, 38, 7, 13), D.GLOW[2])
    tint(cv, ell(cv, 30, 34, 3, 6), D.GLOW[4])
    for y in (20, 34, 48):
        px(cv, 13, y, D.GLOW[4])
        px(cv, 50, y, D.GLOW[4])
    bump(cv, 32, 8, 3, 3, D.GLOW, sep=False)


def art_cave(cv):
    rock = mat3("9a96a4", "746f80", "504c5a", out="2a2832")
    mound = ell(cv, 32, 60, 30, 46) & (cv.YY <= 61)
    separate(cv, mound, rock[0])
    from trees_own import lit_tone
    cv.shaded(mound, np.clip(lit_tone(cv, 32, 60, 30, 46, 0.2), 1, 4), rock.r, rock.out)
    mouth = ell(cv, 32, 62, 16, 26) & (cv.YY <= 61)
    cv.rgba[mouth] = D.DARKSTONE[0]
    for x, y in ((22, 40), (28, 37), (36, 37), (42, 40)):
        tri = polym(cv, [(x - 2, y), (x + 2, y), (x, y + 5)])
        paint(cv, tri, D.BONE, 3, sep=False)
    for x, y in ((10, 30), (48, 24)):
        bump(cv, x, y, 4, 2.4, D.GREEN, sep=False)


def art_portal(cv):
    stone = mat3("a8b0c4", "7c849c", "545a72", out="2c3044")
    D.shadow(cv, 22)
    ring = ell(cv, 32, 34, 22, 26) & ~ell(cv, 32, 34, 15, 19)
    separate(cv, ring, stone[0])
    from trees_own import lit_tone
    cv.shaded(ring, np.clip(lit_tone(cv, 32, 34, 22, 26, 0.2), 1, 4), stone.r, stone.out)
    inner = ell(cv, 32, 34, 15, 19)
    cv.rgba[inner] = D.PURPLE[1]
    for k, r in enumerate((12, 8, 4)):
        tint(cv, ell(cv, 32, 34, r, r * 1.25) & ~ell(cv, 32, 34, r - 1.5, r * 1.25 - 1.5), D.PURPLE[3 if k % 2 == 0 else 2])
    tint(cv, ell(cv, 32, 34, 2, 2.5), D.GLOW[4])
    D.box(cv, 12, 52, 53, 3, 5, stone)
    for a in range(0, 360, 60):
        x, y = 32 + 18.5 * math.cos(math.radians(a)), 34 + 22.5 * math.sin(math.radians(a))
        px(cv, x, y, D.PURPLE[4])


def art_house(cv):
    D.shadow(cv, 28)
    p = mat3("f4e8cc", "e0d0b0", "b4a080", out="5e5038")
    roof, beam_y = small_house(cv, 6, 58, 26, ROOFS["red"][0], p, 3)
    for xx in (6, 55):
        beam(cv, xx, beam_y, xx + 3, 62)
    beam(cv, 6, beam_y, 58, beam_y + 3)
    door(cv, 20, 59, 8, 14, round_top=True, step=None)
    window(cv, 38, 44, 9, 8, sill=False, lit=True)
    foundation_small = rect(cv, 5, 58, 59, 62)
    paint(cv, foundation_small, HSTONE, 2)
    chimney(cv, 42, int(roof.top + 12), 9, HSTONE, w=6)


SMALL_DECOR = {"farmhouse": decor_farmhouse, "manor": decor_manor, "ruined_tower": decor_ruined_tower,
               "waygate": decor_waygate}
SMALL_ART = {"CAVE": (5, art_cave), "PORTAL": (6, art_portal), "HOUSE": (13, art_house)}


def small_picture(fn):
    cv = Canvas(64, 64, 61)
    fn(cv)
    cv.outline()
    return cv.image()


def sheet_row(builder, specs):
    return [builder(s, i).image() for i, s in enumerate(specs)]


def preview(out, people="human", zoom=1, only=None):
    import generate_houses as G
    specs = {"human": (human_house, G.HUMAN), "elf": (elf_house, G.ELF), "dwarf": (dwarf_house, G.DWARF),
             "goblin": (goblin_tent, GOBLIN)}
    if people == "structures":
        imgs = [STRUCTURES[k]().image() for k in STRUCTURES]
        s = Image.new("RGBA", (4 * W, 2 * H), (76, 102, 62, 255))
        for i, im in enumerate(imgs):
            s.alpha_composite(im, ((i % 4) * W, (i // 4) * H))
        s.resize((s.width * zoom, s.height * zoom), Image.NEAREST).save(out)
        return
    fn, sp = specs[people]
    idx = only if only else range(len(sp))
    imgs = [fn(sp[i], i).image() for i in idx]
    per = 5
    rows = (len(imgs) + per - 1) // per
    s = Image.new("RGBA", (per * W, rows * H), (76, 102, 62, 255))
    for i, im in enumerate(imgs):
        s.alpha_composite(im, ((i % per) * W, (i // per) * H))
    s = s.resize((s.width * zoom, s.height * zoom), Image.NEAREST) if zoom != 1 else s
    s.save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        zoom = 1
        if "--zoom" in args:
            i = args.index("--zoom")
            zoom = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        only = [int(a) for a in args[3:]] or None
        preview(args[1], args[2] if len(args) > 2 else "human", zoom, only)
