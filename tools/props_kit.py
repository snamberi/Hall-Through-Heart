"""Surfaces for props, furniture and small builds, drawn in our own code:
solids seen square from the front and a little above with a narrow side
plane on the right (the same perspective the houses use), so every block
shows a lit top, a front and a shaded side.

The faces are filled the way the reference pack's wood and stone read:
bevelled planks (a lit edge over each seam, a shaded one under it) with a
little grain and the odd knot; stone in courses of bevelled blocks with
chips and moss; metal straps with rivets; cloth in soft folds. Light comes
from the upper left. Tones index a decor_own.Mat (0 deepest .. 4 lightest).

Masks are boolean arrays over a trees_own.Canvas; the painters fill a mask
(laying the part's own deep outline colour) and then work details inside it
with tint(), which only touches pixels already drawn.
"""
import random

import numpy as np

import decor_own as D
from decor_own import rect, ell, polym, tint, px, hline, vline, separate  # noqa: F401


# ------------------------------------------------------------------ shapes

def front(cv, x0, x1, y0, y1):
    return rect(cv, x0, y0, x1, y1)


def top(cv, x0, x1, y0, s, t):
    """The top face of a block whose front's top edge is row y0, x0..x1:
    t rows deep, its back edge shifted s px right."""
    if t <= 0:
        return np.zeros(cv.XX.shape, bool)
    k = (y0 - cv.YY) / t
    return (cv.YY < y0) & (cv.YY >= y0 - t) & (cv.XX >= x0 + k * s) & (cv.XX < x1 + k * s)


def side(cv, x1, y0, y1, s, t):
    """The right side plane of the block: s px wide, rising t rows."""
    if s <= 0:
        return np.zeros(cv.XX.shape, bool)
    k = (cv.XX - x1) / s
    return (cv.XX >= x1) & (cv.XX < x1 + s) & (cv.YY >= y0 - k * t) & (cv.YY < y1 - k * t)


def round_corners(cv, mask, r=1):
    """Takes the corner pixels off a mask's bounding box (chunky, soft)."""
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return mask
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    m = mask.copy()
    for (cx, cy, dx, dy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        for i in range(r):
            for j in range(r - i):
                m[cy + dy * j, cx + dx * i] = False
    return m


# ------------------------------------------------------------------ fills

def base(cv, mask, mat, tone, sep=True):
    if sep:
        separate(cv, mask, mat[0])
    cv.fill(mask, mat[tone], mat.out)
    return mask


def _bbox(mask):
    ys, xs = np.nonzero(mask)
    return xs.min(), xs.max() + 1, ys.min(), ys.max() + 1


def planks(cv, mask, mat, n=3, vertical=False, tone=2, seed=0, grain=True, knots=1, edge=True):
    """Fills a face with n bevelled planks (horizontal unless vertical)."""
    base(cv, mask, mat, tone)
    rnd = random.Random(seed)
    x0, x1, y0, y1 = _bbox(mask)
    a0, a1 = (x0, x1) if vertical else (y0, y1)
    b0, b1 = (y0, y1) if vertical else (x0, x1)
    span = a1 - a0
    cuts = [a0 + round(span * k / n) for k in range(n + 1)]
    A = cv.XX if vertical else cv.YY

    def band(lo, hi):
        return mask & (A >= lo) & (A < hi)

    for i in range(n):
        p0, p1 = cuts[i], cuts[i + 1]
        if p1 - p0 < 2:
            continue
        # Every other plank a touch darker; a lit bevel, a shaded underside.
        if i:
            tint(cv, band(p0, p0 + 1), mat[0])
            tint(cv, band(p0 + 1, p0 + 2), mat[min(tone + 1, 4)])
        else:
            tint(cv, band(p0, p0 + 1), mat[min(tone + 1, 4)])
        tint(cv, band(p1 - 1, p1), mat[max(tone - 1, 0)])
        if grain and p1 - p0 >= 4:
            for _ in range(max(1, (b1 - b0) // 9)):
                at = rnd.randint(p0 + 2, p1 - 2)
                g0 = rnd.randint(b0 + 1, max(b0 + 1, b1 - 5))
                ln = rnd.randint(2, 5)
                c = mat[max(tone - 1, 0)]
                for k in range(ln):
                    x, y = (at, g0 + k) if vertical else (g0 + k, at)
                    if mask[y, x]:
                        px(cv, x, y, c)
        if knots and p1 - p0 >= 4 and rnd.random() < 0.5 * knots:
            at = rnd.randint(p0 + 2, p1 - 2)
            g = rnd.randint(b0 + 2, max(b0 + 2, b1 - 3))
            x, y = (at, g) if vertical else (g, at)
            if mask[y, x]:
                px(cv, x, y, mat[0])
                if mask[y - 1, x]:
                    px(cv, x, y - 1, mat[min(tone + 1, 4)])
    if edge:
        tint(cv, mask & (cv.XX < x0 + 1), mat[min(tone + 1, 4)])
        tint(cv, mask & (cv.XX >= x1 - 1), mat[max(tone - 1, 0)])
    return mask


def stones(cv, mask, mat, course=5, block=8, tone=2, seed=0, moss=None, chips=2):
    """Courses of bevelled blocks with staggered joints."""
    base(cv, mask, mat, tone)
    rnd = random.Random(seed)
    x0, x1, y0, y1 = _bbox(mask)
    y = y0
    row = 0
    while y < y1:
        h = min(course, y1 - y)
        x = x0 - (block // 2 if row % 2 else 0) - rnd.randint(0, 2)
        while x < x1:
            w = block + rnd.choice((-2, -1, 0, 0, 1, 2))
            cell = mask & rect(cv, x, y, x + w, y + h)
            if cell.any():
                t = tone + rnd.choice((0, 0, 0, -1, 1)) * (1 if rnd.random() < 0.5 else 0)
                t = min(max(t, 1), 3)
                tint(cv, cell, mat[t])
                tint(cv, cell & rect(cv, x, y, x + w, y + 1), mat[min(t + 1, 4)])
                tint(cv, cell & rect(cv, x, y, x + 1, y + h), mat[min(t + 1, 4)])
                tint(cv, cell & rect(cv, x, y + h - 1, x + w, y + h), mat[max(t - 1, 0)])
                tint(cv, cell & rect(cv, x + w - 1, y, x + w, y + h), mat[0])
            x += w
        if y + h < y1:
            tint(cv, mask & rect(cv, x0, y + h - 1, x1, y + h), mat[0])
        y += h
        row += 1
    for _ in range(chips):
        cx, cy = rnd.randint(x0 + 1, x1 - 2), rnd.randint(y0 + 1, y1 - 2)
        if mask[cy, cx]:
            px(cv, cx, cy, mat[0])
            if cx + 1 < cv.w and mask[cy, cx + 1]:
                px(cv, cx + 1, cy, mat[1])
    if moss is not None:
        for _ in range(3):
            cx, cy = rnd.randint(x0, x1 - 1), y1 - 1 - rnd.randint(0, 2)
            for dx in range(rnd.randint(2, 4)):
                if 0 <= cx + dx < cv.w and mask[cy, cx + dx]:
                    px(cv, cx + dx, cy, moss[2 + (dx % 2)])
    return mask


def top_face(cv, mask, mat, tone=3, lines=0, seed=0):
    """A lit top: a bright front lip, faint boards running back."""
    base(cv, mask, mat, tone)
    x0, x1, y0, y1 = _bbox(mask)
    tint(cv, mask & (cv.YY >= y1 - 1), mat[min(tone + 1, 4)])
    tint(cv, mask & (cv.YY < y0 + 1), mat[max(tone - 1, 0)])
    if lines:
        step = (x1 - x0) / (lines + 1)
        for k in range(1, lines + 1):
            x = round(x0 + k * step)
            tint(cv, mask & (np.abs(cv.XX - 0.5 - x - (y1 - cv.YY) * 0.4) < 0.5) & (cv.YY < y1 - 1), mat[max(tone - 1, 0)])
    return mask


def side_planks(cv, mask, mat, x1, y0, y1, s, t, n=3, tone=1):
    """Planks on a side plane: their seams rise with the plane."""
    base(cv, mask, mat, tone)
    Y = cv.YY + (cv.XX - x1) * t / max(s, 1)
    for k in range(n + 1):
        y = y0 + (y1 - y0) * k / n
        if 0 < k < n:
            tint(cv, mask & (Y >= y) & (Y < y + 1), mat[max(tone - 1, 0)])
            tint(cv, mask & (Y >= y + 1) & (Y < y + 2), mat[min(tone + 1, 4)])
    tint(cv, mask & (cv.XX >= x1 + s - 1), mat[max(tone - 1, 0)])
    return mask


def side_face(cv, mask, mat, tone=1, seams=0, y0=0, y1=0):
    base(cv, mask, mat, tone)
    if seams and y1 > y0:
        for k in range(1, seams + 1):
            y = round(y0 + (y1 - y0) * k / (seams + 1))
            # The seams run up and back with the plane.
            x0, x1, _, _ = _bbox(mask)
            s = max(1, x1 - x0)
            tint(cv, mask & (np.abs(cv.YY - 0.5 - (y - (cv.XX - x0) * 0)) < 0.5), mat[0])
    return mask


def strap(cv, x, y0, y1, w, mat, rivets=3, clip=None):
    """A vertical metal strap with rivets, lit on its left edge."""
    m = rect(cv, x, y0, x + w, y1)
    if clip is not None:
        m &= clip
    tint(cv, m, mat[2])
    tint(cv, m & (cv.XX < x + 1), mat[4])
    tint(cv, m & (cv.XX >= x + w - 1), mat[1])
    if rivets and y1 - y0 > 4:
        for k in range(rivets):
            ry = round(y0 + 2 + (y1 - y0 - 4) * (k / max(1, rivets - 1)))
            cx = x + w // 2
            if m[ry, cx]:
                px(cv, cx, ry, mat[4])
                if ry + 1 < cv.h and m[ry + 1, cx]:
                    px(cv, cx, ry + 1, mat[0])
    return m


def hstrap(cv, x0, x1, y, h, mat, clip=None, rivets=0):
    m = rect(cv, x0, y, x1, y + h)
    if clip is not None:
        m &= clip
    tint(cv, m, mat[2])
    tint(cv, m & (cv.YY < y + 1), mat[4])
    tint(cv, m & (cv.YY >= y + h - 1), mat[1])
    for k in range(rivets):
        rx = round(x0 + 2 + (x1 - x0 - 4) * k / max(1, rivets - 1))
        if m[y + h // 2, rx]:
            px(cv, rx, y + h // 2, mat[4])
    return m


def cloth(cv, mask, mat, folds=3, tone=2, phase=0.0, hem=True):
    """Hanging cloth: soft vertical folds, lit on their left flanks."""
    separate(cv, mask, mat[0])
    x0, x1, y0, y1 = _bbox(mask)
    u = (cv.XX - x0) / max(1, x1 - x0)
    wave = np.sin((u * folds + phase) * 2 * np.pi)
    t = np.where(wave > 0.55, tone + 1, np.where(wave > -0.2, tone, tone - 1))
    t = np.where(u < 0.08, tone + 1, t)
    t = np.where(u > 0.92, tone - 1, t)
    t = np.clip(t, 0, 4).astype(int)
    cv.shaded(mask, t, mat.r, mat.out)
    if hem:
        tint(cv, mask & (cv.YY >= y1 - 1), mat[max(tone - 1, 0)])
    return mask


def log_end(cv, cx, cy, rx, ry, wood, bark=None):
    """The cut end of a log or post: rings, lit rim."""
    m = ell(cv, cx, cy, rx, ry)
    base(cv, m, bark or wood, 2)
    inner = ell(cv, cx, cy, rx - 1, ry - 0.8)
    tint(cv, inner, wood[4])
    tint(cv, ell(cv, cx, cy, max(rx - 2.2, 0.6), max(ry - 1.6, 0.5)), wood[3])
    if rx > 2.5:
        tint(cv, ell(cv, cx + 0.3, cy, 0.8, 0.6), wood[2])
    return m


def round_post(cv, x, y0, y1, w, mat, cap=True, seed=0):
    """A round upright post: lit left, shaded right, a cut top with rings."""
    m = rect(cv, x - w / 2, y0, x + w / 2, y1)
    separate(cv, m, mat[0])
    u = (cv.XX - x) / (w / 2)
    t = np.where(u < -0.55, 3, np.where(u < 0.2, 2, 1))
    cv.shaded(m, t.astype(int), mat.r, mat.out)
    rnd = random.Random(seed)
    for _ in range(max(1, int((y1 - y0) / 6))):
        gy = rnd.randint(int(y0) + 2, max(int(y0) + 2, int(y1) - 3))
        gx = int(x - w / 2 + 1 + rnd.random() * (w - 2))
        for k in range(rnd.randint(2, 3)):
            if m[gy + k, gx]:
                px(cv, gx, gy + k, mat[1])
    if cap:
        log_end(cv, x, y0, w / 2, max(1.2, w / 4), mat)
    return m


def gleam(cv, x, y, mat, solid=True):
    """A single bright spot with a dark speck below-right."""
    if not solid or cv.rgba[int(y), int(x), 3] >= 200:
        px(cv, x, y, mat[4])
