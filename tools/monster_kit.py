"""What every hand-drawn monster shares, and nothing more: the palette
helpers, solid shapes lit from the upper left, the canvas that paints them
in five tones and outlines the whole creature, the frame size and ground
line, and the sheet layout the game reads. The creatures themselves are
drawn one by one in tools/monsters/, each by its own routine.

Shapes return (inside, normal x, normal y, normal z) over the frame's grid;
a creature is painted back to front, far limbs first, near limbs last with a
seam where they cross the body.

Sheets: the nine rows of EnemyAnimator.ROWS plus the pets' rest, scratch
and stretch, eight columns, square frames facing right (the game mirrors
them). Frames are 96 pixels, or 128 for the big ones; the ground line sits
24 pixels below the middle of the frame either way.
"""
import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "assets", "sprites", "enemies")
ROWS = [("idle", 4), ("walk", 8), ("windup", 6), ("lunge", 6), ("hurt", 3), ("death", 8), ("rest", 4), ("scratch", 4), ("stretch", 4)]
LIGHT = np.array([-0.5, -0.72, 0.48])
LIGHT = LIGHT / np.linalg.norm(LIGHT)

F = 96
GROUND = 72
YY = XX = None


def frame(size):
    """Sets the frame size for what is drawn next (96 or 128)."""
    global F, GROUND, YY, XX
    F = size
    GROUND = size // 2 + 24
    YY, XX = np.mgrid[0:F, 0:F].astype(float) + 0.5


frame(96)


def C(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def ramp(*hexes):
    return [C(h) for h in hexes]


def darker(tones, k=0.8):
    return [tuple(int(v * k) for v in t[:3]) + (t[3] if len(t) > 3 else 255,) for t in tones]


def lerp(a, b, t):
    return a + (b - a) * t


# ------------------------------------------------------------------ shapes
def ellipse(cx, cy, rx, ry, tufts=None):
    dx = (XX - cx) / rx
    dy = (YY - cy) / ry
    d = np.sqrt(dx * dx + dy * dy)
    edge = np.ones_like(d)
    if tufts:
        edge = edge + _tufts(np.arctan2(dy, dx), tufts)
    inside = d <= edge
    nz = np.sqrt(np.clip(1.0 - (d / edge) ** 2, 0.0, 1.0))
    return inside, dx / np.maximum(edge, 1e-6), dy / np.maximum(edge, 1e-6), nz


def capsule(ax, ay, bx, by, ra, rb, tufts=None):
    vx, vy = bx - ax, by - ay
    length2 = max(vx * vx + vy * vy, 1e-6)
    t = np.clip(((XX - ax) * vx + (YY - ay) * vy) / length2, 0.0, 1.0)
    px, py = ax + vx * t, ay + vy * t
    ox, oy = XX - px, YY - py
    r = ra + (rb - ra) * t
    d = np.sqrt(ox * ox + oy * oy)
    edge = r.copy()
    if tufts:
        edge = r * (1.0 + _tufts(np.arctan2(oy, ox), tufts))
    inside = d <= edge
    nz = np.sqrt(np.clip(1.0 - (d / np.maximum(edge, 1e-6)) ** 2, 0.0, 1.0))
    return inside, ox / np.maximum(edge, 1e-6), oy / np.maximum(edge, 1e-6), nz


def polygon(points, nx=0.0, ny=0.0):
    """A flat polygon (an ear, a shard, a plate) facing (nx, ny)."""
    inside = np.zeros((F, F), bool)
    n = len(points)
    for k in range(n):
        x0, y0 = points[k]
        x1, y1 = points[(k + 1) % n]
        crosses = (y0 <= YY) != (y1 <= YY)
        with np.errstate(divide="ignore", invalid="ignore"):
            xcut = x0 + (YY - y0) / (y1 - y0) * (x1 - x0)
        inside ^= crosses & (XX < xcut)
    z = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
    return inside, np.full((F, F), nx), np.full((F, F), ny), np.full((F, F), z)


def _tufts(angle, spec):
    lo, hi, count, depth = spec
    a = np.mod(angle - lo, math.tau)
    span = np.mod(hi - lo, math.tau)
    on = a <= span
    saw = np.abs(np.mod(a / span * count, 1.0) - 0.5) * 2.0
    return np.where(on, depth * (1.0 - saw) * np.sin(np.clip(a / span, 0, 1) * math.pi) ** 0.5, 0.0)


def union(*shapes):
    """Shapes as one mass: the surface standing furthest out wins."""
    inside = np.zeros((F, F), bool)
    nx = np.zeros((F, F))
    ny = np.zeros((F, F))
    nz = np.full((F, F), -1.0)
    for s_in, s_nx, s_ny, s_nz in shapes:
        take = s_in & (s_nz > nz)
        nx = np.where(take, s_nx, nx)
        ny = np.where(take, s_ny, ny)
        nz = np.where(take, s_nz, nz)
        inside |= s_in
    return inside, nx, ny, np.clip(nz, 0, 1)


def cut(shape, mask):
    """A shape with the pixels of `mask` taken out of it."""
    inside, nx, ny, nz = shape
    return inside & ~mask, nx, ny, nz


def ik(a, target, l1, l2, bend):
    """The middle joint of a two-part limb from a to target; bend +1 bows it
    to the right of the a->target line on screen, -1 to the left."""
    dx, dy = target[0] - a[0], target[1] - a[1]
    d = max(min(math.hypot(dx, dy), l1 + l2 - 0.01), abs(l1 - l2) + 0.01)
    k = (l1 * l1 - l2 * l2 + d * d) / (2 * d)
    h = math.sqrt(max(l1 * l1 - k * k, 0.0))
    n = max(math.hypot(dx, dy), 1e-6)
    ux, uy = dx / n, dy / n
    return (a[0] + ux * k - uy * h * bend, a[1] + uy * k + ux * h * bend)


# ------------------------------------------------------------------ canvas
def _shrink(m):
    out = m.copy()
    out[1:, :] &= m[:-1, :]
    out[:-1, :] &= m[1:, :]
    out[:, 1:] &= m[:, :-1]
    out[:, :-1] &= m[:, 1:]
    return out


def _grow(m):
    out = m.copy()
    out[1:, :] |= m[:-1, :]
    out[:-1, :] |= m[1:, :]
    out[:, 1:] |= m[:, :-1]
    out[:, :-1] |= m[:, 1:]
    return out


class Canvas:
    def __init__(self):
        self.rgba = np.zeros((F, F, 4), np.uint8)
        self.layer = np.full((F, F), -1, int)
        self.count = 0
        self.body = np.zeros((F, F), bool)
        self.glow = np.zeros((F, F), bool)

    def paint(self, shape, tones, seam=None, bands=(0.86, 0.55, 0.14, -0.3), only=None, under=False, alpha=None):
        """Fills a shape lit from the upper left in its five tones. `seam` is
        drawn along its edge where it lies over what is already there (a
        near leg over the body); `under` paints only empty pixels."""
        inside, nx, ny, nz = shape
        if under:
            inside = inside & (self.layer < 0)
        lit = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
        tone = np.select([lit > bands[0], lit > bands[1], lit > bands[2], lit > bands[3]], [0, 1, 2, 3], 4)
        before = self.layer >= 0
        self.count += 1
        for k in range(5):
            m = inside & (tone == k)
            colour = tones[k]
            if alpha is not None:
                colour = colour[:3] + (alpha,)
            self.rgba[m] = colour
        if seam is not None:
            edge = inside & ~_shrink(inside) & before
            if only is not None:
                edge &= only
            self.rgba[edge] = seam
        self.layer[inside] = self.count
        self.glow[inside] = False
        return inside

    def flat(self, mask, colour, glow=False):
        """Fills a mask in one colour (eyes, glows, markings)."""
        self.rgba[mask] = colour
        self.count += 1
        self.layer[mask] = self.count
        self.glow[mask] = glow

    def put(self, x, y, colour, glow=False):
        x, y = int(math.floor(x)), int(math.floor(y))
        if 0 <= x < F and 0 <= y < F:
            self.rgba[y, x] = colour
            self.glow[y, x] = glow
            if self.layer[y, x] < 0:
                self.count += 1
                self.layer[y, x] = self.count

    def line(self, a, b, colour, glow=False):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for k in range(n + 1):
            t = k / max(n, 1)
            self.put(lerp(a[0], b[0], t), lerp(a[1], b[1], t), colour, glow)

    def mask_of(self, shape):
        return shape[0]

    def outline(self, colour, skip_glow=False):
        filled = self.layer >= 0
        if skip_glow:
            filled = filled & ~self.glow
        ring = _grow(filled) & ~(self.layer >= 0)
        self.rgba[ring] = colour
        self.layer[ring] = 0

    def halo(self, colour, alpha=90, reach=1):
        """A soft light around glowing pixels, under everything else."""
        m = self.glow.copy()
        for _ in range(reach):
            m = _grow(m)
        m &= self.layer < 0
        self.rgba[m] = colour[:3] + (alpha,)

    def shadow(self, cx, half, alpha=70, ry=2.6):
        for y in range(int(GROUND - ry), int(GROUND + ry) + 1):
            w = half * math.sqrt(max(0.0, 1 - ((y - GROUND) / ry) ** 2))
            for x in range(int(cx - w), int(cx + w) + 1):
                if 0 <= x < F and 0 <= y < F and self.rgba[y, x, 3] == 0:
                    self.rgba[y, x] = (0, 0, 0, alpha)

    def image(self):
        return Image.fromarray(self.rgba, "RGBA")


# ------------------------------------------------------------------ sheets
def sheet(draw, anims, size=96):
    frame(size)
    img = Image.new("RGBA", (8 * F, len(ROWS) * F), (0, 0, 0, 0))
    for row, (name, count) in enumerate(ROWS):
        frames = anims[name]
        for col in range(count):
            img.paste(draw(frames[col % len(frames)]), (col * F, row * F))
    return img


def save(name, draw, anims, size=96):
    import monster_restyle
    img = sheet(draw, anims, size)
    if name in monster_restyle.MONSTERS:
        img = monster_restyle.restyle_sheet(img)
    img.save(os.path.join(OUT, name + ".png"))


def preview(name, draw, anims, path, size=96, zoom=3, rows=("idle", "walk", "windup", "lunge", "hurt", "death")):
    """A zoomed look at some rows, on grass, for checking by eye."""
    frame(size)
    picked = [(n, c) for n, c in ROWS if n in rows]
    img = Image.new("RGBA", (8 * F, len(picked) * F), (104, 132, 84, 255))
    for row, (anim, count) in enumerate(picked):
        frames = anims[anim]
        for col in range(count):
            img.alpha_composite(draw(frames[col % len(frames)]), (col * F, row * F))
    img.resize((img.width * zoom, img.height * zoom), Image.NEAREST).save(path)
