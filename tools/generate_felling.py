"""Felling art for every tree that gives wood: how each one comes down, and
what it leaves. One row per tree (in Flora.WOODEN order), six cells of
192 x 176, the tree's foot at FOOT_AT in each:

    0..2  toppling: leaning 20, 45 and 70 degrees, falling to the right;
          only the tree above the axe's cut falls, the stump stays
    3     lying on the ground (turned exactly a quarter)
    4     its own trunk and boughs, the leaves shaken off, lying beside the stump
    5     its stump: its own roots and bark, the cut face on top with rings

Everything is taken from the tree as tools/trees_own.py draws it, part by
part: its leaves, its wood (with the trunk the leaves hide, which runs on
up inside a pine to near its tip) and its grass. So the log is only wood
(no scrap of leaf or leaf outline is left on it) and the stump is the
tree's own trunk below the cut.

The leaning frames are turned before they are outlined: the picture
without its outline is enlarged 4x with EPX (diagonal steps rounded, not
copied as blocks), each pixel of the frame takes the colour under its
centre, lone specks and pinholes are tidied, and then the outline is drawn
fresh, one pixel, each part in its own colour. So the outline never
breaks or doubles. Nothing is rotated in the game.

Solid pixels carry their kind in the alpha as the tree sheets do (leaves
255, fruit 253, the rest 254), so the season shader turns only the leaves
of a falling tree too.

Also writes scripts/world/fell_data.gd: each tree's trunk at the height
an axe bites (left and right of its foot), for the chop notch.

Run: python3 tools/generate_felling.py (after tools/trees_own.py).
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import trees_own as T  # noqa: E402

SPRITES = os.path.join(HERE, "..", "assets", "sprites")
SCRIPTS = os.path.join(HERE, "..", "scripts", "world")

CELL = (192, 176)
FOOT_AT = (40, 122)
FRAMES = 6
# Flora.WOODEN, in order.
WOODEN = [0, 1, 2, 3, 4, 5, 6, 9, 12, 20, 21, 22, 23, 24, 25, 26, 27,
          28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 41]
## How far above its foot a tree is cut (resource_node.gd's notch is here).
CUT = 9
## Fresh-cut wood, deepest first.
FACE = T.R("6e4a2c", "9a7046", "c49a66", "dcbc88", "f0dcae")
FACE_OUT = T.C("4a301c")


class Parts:
    """A tree's pieces before their outline: colour, outline colour and kind
    per pixel, in the tree's own picture, its foot at (fx, fy)."""

    def __init__(self, rgba, out, kind):
        self.rgba, self.out, self.kind = rgba, out, kind

    def solid(self):
        return self.rgba[..., 3] >= 200

    def only(self, mask):
        r = self.rgba.copy()
        r[~mask] = 0
        o = self.out.copy()
        o[~mask] = 0
        k = self.kind.copy()
        k[~mask] = 0
        return Parts(r, o, k)


def _trunk_run(solid, y, cx):
    """The run of solid pixels in row y nearest x = cx: (left, right)."""
    xs = np.nonzero(solid[y])[0]
    if not len(xs):
        return None
    x = int(xs[np.argmin(np.abs(xs - cx))])
    l = r = x
    while l > 0 and solid[y, l - 1]:
        l -= 1
    while r < solid.shape[1] - 1 and solid[y, r + 1]:
        r += 1
    return l, r


def _tree(look):
    cv = T.draw(T.TALL[look], look, keep=True)
    whole = Parts(cv.bare_rgba, cv.bare_out, cv.bare_kind)
    wk = np.where(cv.wood[..., 3] >= 200, T.WOOD, 0).astype(np.uint8)
    wood = Parts(cv.wood.copy(), cv.wood_out.copy(), wk)
    fx, fy = cv.w // 2, cv.foot
    cut = fy - CUT
    run = _trunk_run(wood.solid(), cut, fx) or (fx - 3, fx + 3)
    return cv, whole, wood, (fx, fy), cut, run


def _pale_end(parts, cut, run):
    """The cut end of what falls: the row just above the cut shows fresh
    wood across the trunk's width."""
    l, r = run
    y = cut - 1
    for x in range(l, r + 1):
        if parts.kind[y, x] == T.WOOD or parts.rgba[y, x, 3] < 200:
            u = (x - l) / max(r - l, 1)
            parts.rgba[y, x] = FACE[3] if u < 0.35 else FACE[2] if u < 0.8 else FACE[1]
            parts.out[y, x] = FACE_OUT
            parts.kind[y, x] = T.WOOD


def _falling(whole, wood, cut, run):
    """What comes down: everything above the cut but the grass, and the
    leaves that hang lower than the cut (a pine's skirt goes with it)."""
    rows = np.arange(whole.rgba.shape[0])[:, None]
    leafy = (whole.kind == T.LEAVES) | (whole.kind == T.FRUIT)
    keep = whole.solid() & (whole.kind != T.GROUND) & ((rows < cut) | leafy)
    # The wood the leaves hide does not show through them: only what shows.
    parts = whole.only(keep)
    _pale_end(parts, cut, run)
    return parts


def _log(wood, cut, run):
    """Its own wood above the cut, the trunk the leaves hid included."""
    rows = np.arange(wood.rgba.shape[0])[:, None]
    parts = wood.only(wood.solid() & (rows < cut))
    _pale_end(parts, cut, run)
    return parts


def _epx(ids):
    """EPX / Scale2x on an id picture: twice the size, diagonals rounded."""
    p = np.pad(ids, 1, mode="edge")
    P = p[1:-1, 1:-1]
    A, B, C, D = p[:-2, 1:-1], p[1:-1, 2:], p[1:-1, :-2], p[2:, 1:-1]
    o1 = np.where((C == A) & (C != D) & (A != B), A, P)
    o2 = np.where((A == B) & (A != C) & (B != D), B, P)
    o3 = np.where((D == C) & (D != B) & (C != A), C, P)
    o4 = np.where((B == D) & (B != A) & (D != C), D, P)
    h, w = ids.shape
    out = np.empty((h * 2, w * 2), dtype=ids.dtype)
    out[0::2, 0::2], out[0::2, 1::2], out[1::2, 0::2], out[1::2, 1::2] = o1, o2, o3, o4
    return out


def _ids(parts):
    """Each distinct (colour, outline colour, kind) as one id; 0 is empty."""
    h, w = parts.kind.shape
    key = np.concatenate([parts.rgba, parts.out, parts.kind[..., None]], axis=2).reshape(-1, 9)
    key[parts.rgba.reshape(-1, 4)[:, 3] < 200] = 0
    table, inverse = np.unique(key, axis=0, return_inverse=True)
    return inverse.reshape(h, w), table


def _from_ids(ids, table):
    t = table[ids]
    rgba = t[..., 0:4].astype(np.uint8)
    out = t[..., 4:8].astype(np.uint8)
    kind = t[..., 8].astype(np.uint8)
    return Parts(rgba, out, kind)


def _tidy(parts):
    """No lone specks and no pinholes after turning."""
    solid = parts.solid()
    h, w = solid.shape

    def count(m):
        n = np.zeros(m.shape, int)
        n[1:] += m[:-1]
        n[:-1] += m[1:]
        n[:, 1:] += m[:, :-1]
        n[:, :-1] += m[:, 1:]
        return n
    lone = solid & (count(solid) <= 1)
    parts.rgba[lone] = 0
    parts.kind[lone] = 0
    solid = parts.solid()
    holes = ~solid & (count(solid) >= 3)
    for y, x in zip(*np.nonzero(holes)):
        for dy, dx in ((0, -1), (-1, 0), (0, 1), (1, 0)):
            yy, xx = y + dy, x + dx
            if 0 <= yy < h and 0 <= xx < w and solid[yy, xx]:
                parts.rgba[y, x] = parts.rgba[yy, xx]
                parts.out[y, x] = parts.out[yy, xx]
                parts.kind[y, x] = parts.kind[yy, xx]
                break
    return parts


def _turned(parts, pivot, degrees, foot):
    """The falling part turned clockwise about the cut by `degrees`, as a
    cell (before its outline): the stump stands where it was."""
    ids, table = _ids(parts)
    big = _epx(_epx(ids))
    s = 4
    t = math.radians(degrees)
    px, py = pivot
    ys, xs = np.mgrid[0:CELL[1], 0:CELL[0]]
    # The pivot's place in the cell.
    cx = FOOT_AT[0] + (px - foot[0])
    cy = FOOT_AT[1] + (py - foot[1])
    dx = xs + 0.5 - cx
    dy = ys + 0.5 - cy
    # Back from the frame to the picture: turn the other way.
    sx = px + dx * math.cos(t) + dy * math.sin(t)
    sy = py - dx * math.sin(t) + dy * math.cos(t)
    bx = np.floor(sx * s).astype(int)
    by = np.floor(sy * s).astype(int)
    inside = (bx >= 0) & (by >= 0) & (bx < big.shape[1]) & (by < big.shape[0])
    cell = np.zeros((CELL[1], CELL[0]), dtype=ids.dtype)
    cell[inside] = big[by[inside], bx[inside]]
    return _tidy(_from_ids(cell, table))


def _lying(parts, cut, run):
    """Turned exactly a quarter (top to the right), lying on the ground with
    its cut end just past the stump."""
    r = np.ascontiguousarray(np.rot90(parts.rgba, k=-1))
    o = np.ascontiguousarray(np.rot90(parts.out, k=-1))
    k = np.ascontiguousarray(np.rot90(parts.kind, k=-1))
    h = parts.rgba.shape[0]
    mid = (run[0] + run[1]) / 2
    half = (run[1] - run[0] + 1) / 2
    # After the turn, picture (y, x) sits at (x, h - 1 - y): the cut end's
    # column is h - cut, the trunk's middle row is mid.
    x = int(round(FOOT_AT[0] + half + 3 - (h - cut)))
    y = int(round(FOOT_AT[1] - half - 1 - mid))
    out = Parts(np.zeros((CELL[1], CELL[0], 4), np.uint8), np.zeros((CELL[1], CELL[0], 4), np.uint8),
                np.zeros((CELL[1], CELL[0]), np.uint8))
    rh, rw = k.shape
    ys = slice(max(0, y), min(CELL[1], y + rh))
    xs = slice(max(0, x), min(CELL[0], x + rw))
    sy = slice(ys.start - y, ys.stop - y)
    sx = slice(xs.start - x, xs.stop - x)
    out.rgba[ys, xs] = r[sy, sx]
    out.out[ys, xs] = o[sy, sx]
    out.kind[ys, xs] = k[sy, sx]
    return out


def _finish(parts, shadow=False):
    """Outlined, its kinds marked in the alpha, with a soft shadow on the
    ground under it when it lies there."""
    rgba, kind = T.outlined(parts.rgba, parts.out, parts.kind)
    rgba = T.marked(rgba, kind)
    if shadow:
        solid = rgba[..., 3] >= 200
        under = np.zeros_like(solid)
        under[2:] = solid[:-2]
        # Only along the ground: the lowest two rows of each column.
        low = np.zeros_like(solid)
        for x in range(solid.shape[1]):
            ys = np.nonzero(solid[:, x])[0]
            if len(ys):
                y = ys[-1]
                for d in (1, 2):
                    if y + d < solid.shape[0]:
                        low[y + d, x] = True
        shade = (under | low) & ~solid
        rgba[shade] = (0, 0, 0, 60)
    return Image.fromarray(rgba, "RGBA")


def _bark_tones(wood, cut, run):
    """The tree's own bark, lightest first: four tones read off its trunk
    just below the cut (oak brown, birch white, char black...)."""
    seen = {}
    for y in range(cut, cut + 5):
        for x in range(run[0], run[1] + 1):
            if wood.rgba[y, x, 3] >= 200:
                c = tuple(int(v) for v in wood.rgba[y, x])
                seen[c] = seen.get(c, 0) + 1
    tones = sorted(seen, key=lambda c: -(c[0] * 0.299 + c[1] * 0.587 + c[2] * 0.114))
    if not tones:
        return list(reversed(T.BARK[1:]))
    while len(tones) < 4:
        tones.append(T.darker(tones[-1], 0.8))
    # Lightest, two middles, darkest.
    n = len(tones)
    return [tones[0], tones[n // 3], tones[(2 * n) // 3], tones[-1]]


def _stump(wood, whole, foot, cut, run, look):
    """Its own stump: a short drum in the tree's own bark, flaring into its
    own roots, cut flat with a broad face of fresh wood (rings round a dark
    heart, a drying crack, a lit edge) and a little torn lip where the last
    fibres gave as it fell; chips and its grass round its foot."""
    fx, fy = foot
    h, w = wood.kind.shape
    rows = np.arange(h)[:, None]
    # The roots as drawn (the lowest rows of its wood), and its grass.
    parts = wood.only(wood.solid() & (rows >= fy - 4))
    grass = whole.solid() & (whole.kind == T.GROUND)
    parts.rgba[grass] = whole.rgba[grass]
    parts.out[grass] = whole.out[grass]
    parts.kind[grass] = T.GROUND
    tones = _bark_tones(wood, cut, run)
    rim_out = wood.out[cut + 1, (run[0] + run[1]) // 2]
    if rim_out[3] < 200:
        rim_out = T.BARK_OUT
    mid = (run[0] + run[1] + 1) / 2
    width = max(run[1] - run[0] + 1, 8)
    half = width / 2
    ry = max(2.0, width * 0.26)
    top = cut
    # The drum: a little wider toward the ground, lit on its left, grooved.
    for y in range(top, fy + 1):
        flare = max(0.0, (y - (fy - 3)) * 0.8)
        x0, x1 = mid - half - flare, mid + half + flare
        for x in range(int(math.floor(x0)), int(math.ceil(x1))):
            if not 0 <= x < w:
                continue
            u = (x + 0.5 - x0) / (x1 - x0)
            k = 0 if u < 0.22 else 1 if u < 0.5 else 2 if u < 0.8 else 3
            if 0.3 < u < 0.85 and (x * 3 + y // 3) % 4 == 0:
                k = min(3, k + 1)
            parts.rgba[y, x] = tones[k]
            parts.out[y, x] = rim_out
            parts.kind[y, x] = T.WOOD
    # The cut face, seen a little from above.
    cy = top
    for y in range(int(cy - ry - 1), int(cy + ry + 1)):
        for x in range(int(mid - half - 1), int(mid + half + 1)):
            u = (x + 0.5 - mid) / half
            v = (y + 0.5 - cy) / ry
            d = u * u + v * v
            if d > 1.0 or not (0 <= y < h and 0 <= x < w):
                continue
            rad = math.sqrt(d)
            if rad > 0.78:
                # The bark rim: lit across the back, in shade at the front.
                c = tones[0] if v < 0 and u < 0.3 else tones[1] if v < 0 else tones[2]
            else:
                c = FACE[3]
                if u + v < -0.55:
                    c = FACE[4]
                if abs(rad - 0.5) < 0.1 and width >= 9:
                    c = FACE[2]
                if rad < 0.2 or (rad < 0.3 and width >= 11):
                    c = FACE[1]
                # A drying crack from the heart toward the lower right.
                if 0.25 < u < 0.75 and abs(v - 0.35 - u * 0.4) < 0.22 and width >= 9:
                    c = FACE[1]
                # The front edge of the face, just in from the rim, in shade.
                if v > 0.45 and rad > 0.62:
                    c = FACE[2]
            parts.rgba[y, x] = c
            parts.out[y, x] = rim_out if rad > 0.78 else FACE_OUT
            parts.kind[y, x] = T.WOOD
    # The torn lip at the back right, on the side it fell: one or two
    # splinters a pixel or two high.
    lip_y = int(cy - ry)
    lip_x = int(mid + half * 0.45)
    for dx, tall in ((0, 2), (1, 1)) if width >= 9 else ((0, 1),):
        for j in range(tall):
            y, x = lip_y - j, lip_x + dx
            if 0 <= y < h and 0 <= x < w:
                parts.rgba[y, x] = FACE[3] if j == tall - 1 else FACE[2]
                parts.out[y, x] = FACE_OUT
                parts.kind[y, x] = T.WOOD
    rgba, kind = T.outlined(parts.rgba, parts.out, parts.kind)
    rgba = T.marked(rgba, kind)
    # A soft shadow round its foot, darker where it meets the ground.
    sh = half + 5
    for y in range(fy - 3, fy + 4):
        for x in range(int(mid - sh - 1), int(mid + sh + 2)):
            if not (0 <= y < h and 0 <= x < w) or rgba[y, x, 3] >= 200:
                continue
            u = (x + 0.5 - (mid + 1)) / sh
            v = (y - fy) / 2.8
            if u * u + v * v <= 1.0:
                a = 110 if u * u + v * v < 0.35 else 70
                rgba[y, x] = (0, 0, 0, max(int(rgba[y, x, 3]), a))
    # Chips flung round its foot: flecks of fresh wood on the grass (no
    # outline, like the ground's own flecks).
    rnd = random.Random(look * 31 + 7)
    placed = 0
    for _ in range(40):
        if placed >= 4:
            break
        x = int(mid + rnd.choice((-1, 1)) * rnd.uniform(half + 4, half + 11))
        y = fy + rnd.randint(-2, 2)
        if 0 <= x < w - 1 and 0 <= y < h and (rgba[y - 1:y + 2, x - 1:x + 3, 3] < 200).all():
            rgba[y, x] = FACE[3][:3] + (254,)
            if rnd.random() < 0.5:
                rgba[y, x + 1] = FACE[1][:3] + (254,)
            placed += 1
    cell = Image.new("RGBA", CELL, (0, 0, 0, 0))
    cell.paste(Image.fromarray(rgba, "RGBA"), (FOOT_AT[0] - fx, FOOT_AT[1] - fy))
    return cell


def cells(look):
    cv, whole, wood, foot, cut, run = _tree(look)
    falling = _falling(whole, wood, cut, run)
    pivot = ((run[0] + run[1] + 1) / 2, cut)
    frames = [_finish(_turned(falling, pivot, d, foot)) for d in (20, 45, 70)]
    frames.append(_finish(_lying(falling, cut, run), shadow=True))
    frames.append(_finish(_lying(_log(wood, cut, run), cut, run), shadow=True))
    frames.append(_stump(wood, whole, foot, cut, run, look))
    return frames, (run[0] - foot[0], run[1] - foot[0])


def main():
    rows = []
    trunks = {}
    for look in WOODEN:
        frames, trunk = cells(look)
        rows.append(frames)
        trunks[look] = trunk
    sheet = Image.new("RGBA", (CELL[0] * FRAMES, CELL[1] * len(rows)), (0, 0, 0, 0))
    for i, frames in enumerate(rows):
        for k, cell in enumerate(frames):
            sheet.paste(cell, (k * CELL[0], i * CELL[1]))
    sheet.save(os.path.join(SPRITES, "flora_fell.png"))
    lines = ["extends RefCounted",
             "## Generated by tools/generate_felling.py: each wooden tree's trunk where",
             "## an axe bites, as [left, right] pixels from its foot (as drawn, unflipped).",
             "",
             "const TRUNKS := {"]
    for look, (l, r) in trunks.items():
        lines.append("\t%d: [%d, %d]," % (look, l, r))
    lines.append("}")
    with open(os.path.join(SCRIPTS, "fell_data.gd"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("felling art for", len(rows), "trees")


if __name__ == "__main__":
    main()
