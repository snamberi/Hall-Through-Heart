"""Hall Through Heart's decorations, furniture and props, drawn by our own
code in the reference pack's look (.claude/skills/hth-dimraeth-reference):
chunky wood with visible thickness, stone in grey-violet, every part edged
1 px in its own material's deep tone (never black), light from the upper
left, calm faces with a few big details instead of grain.

Frames are 64 x 64 like the rest of decor.png: the prop stands centred on
x 32 with its foot on row 61 (the prop's origin is row 53), and nothing but
the big pieces (BIG in fit_one_tile) is wider than one 44 px tile.

Painters take a trees_own.Canvas and draw; generate_flora.decor() uses
PROPS here before its older drawings. Props that burn are drawn unlit and
keep their wicks, bowls and hearth where tools/generate_fire_props.py
lights them.

    python3 tools/decor_own.py --preview OUT.png [names...] [--zoom N]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from trees_own import Canvas, C, R, darker, bezier, tube, ellipse_mask, lit_tone, separate, _tone  # noqa: E402
import trees_own as T  # noqa: E402


class Canvas(Canvas):
    """The tree canvas, with a lit rim: after the outline goes on, the pixels
    just inside it on the upper and left sides step one tone up their own
    material's ramp. The light comes from the upper left, so every prop's
    lit edges read against the ground and its form turns at game size.
    Colours that belong to no ramp (metal glints, flames, glass) are left."""

    def outline(self):
        flat = self.rgba.copy()
        prop_relief(self)
        super().outline()
        _bare_specks(self, flat)
        _keep_outline_darker(self, flat)
        rim_light(self)


_UP = None
_DN = None


def _ramp_down():
    """Every material ramp in the prop modules: colour -> one tone darker."""
    global _DN
    if _DN is not None:
        return _DN
    dn = {}
    for v in _all_mats():
        r = [tuple(int(c) for c in t[:3]) for t in v.r]
        for k in range(1, len(r)):
            dn.setdefault(r[k], r[k - 1])
    _DN = dn
    return dn


def _all_mats():
    out = []
    for name in ("decor_own", "props_kit", "props_own", "decor_redraw", "buildings_own"):
        mod = sys.modules.get(name)
        if mod is None:
            continue
        for v in list(vars(mod).values()):
            if isinstance(v, Mat):
                out.append(v)
            elif isinstance(v, (list, tuple)):
                out += [x for x in v if isinstance(x, Mat)]
    return out


def _darker(c, dn):
    lum = lambda q: 0.299 * q[0] + 0.587 * q[1] + 0.114 * q[2]
    n = dn.get(c)
    if n is None or lum(c) - lum(n) < 14:
        n = (int(c[0] * 0.78), int(c[1] * 0.76), int(c[2] * 0.82))
    return n


def _bare_specks(cv, flat, most=8):
    """Tiny loose bits (a straw sticking out, a drop of spray) stay bare:
    no outline ring round a speck of a few pixels, only round real parts."""
    try:
        from scipy import ndimage
    except ImportError:
        return
    was = flat[..., 3] >= 200
    lab, n = ndimage.label(was, structure=np.ones((3, 3)))
    if not n:
        return
    sizes = ndimage.sum(was, lab, range(1, n + 1))
    small = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z <= most])
    big = was & ~small
    ring = (cv.rgba[..., 3] >= 200) & ~was
    # A one-pixel tip poking out of a part (a straw, a splinter) is bare
    # too: the part's own outline runs beside it, but no cap goes round it.
    n4 = np.zeros(was.shape, int)
    n4[1:] += was[:-1]
    n4[:-1] += was[1:]
    n4[:, 1:] += was[:, :-1]
    n4[:, :-1] += was[:, 1:]
    tip = big & (n4 <= 1)
    # And a one-pixel strand (a hanging straw, a fringe thread): empty on
    # both its sides.
    L = np.zeros_like(was); L[:, 1:] = was[:, :-1]
    R = np.zeros_like(was); R[:, :-1] = was[:, 1:]
    U = np.zeros_like(was); U[1:] = was[:-1]
    Dn = np.zeros_like(was); Dn[:-1] = was[1:]
    tip |= big & ((~L & ~R) | (~U & ~Dn))
    small = small | tip
    big = big & ~tip
    near_small = ndimage.binary_dilation(small, structure=np.ones((3, 3)))
    near_big = ndimage.binary_dilation(big, structure=np.ones((3, 3)))
    bare = ring & near_small & ~near_big
    cv.rgba[bare] = flat[bare]
    if hasattr(cv, "kind") and cv.kind is not None:
        try:
            cv.kind[bare] = 0
        except Exception:
            pass


def _keep_outline_darker(cv, flat):
    """Where the relief shade sits against the outline and made the inside
    darker than the outline allows, give that pixel back its flat tone."""
    a = cv.rgba
    lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
    flum = 0.299 * flat[..., 0] + 0.587 * flat[..., 1] + 0.114 * flat[..., 2]
    solid = a[..., 3] >= 200
    was = flat[..., 3] >= 200
    ring = solid & ~was
    h, w = solid.shape
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nb = np.zeros((h, w), bool)
        nl_ = np.zeros((h, w))
        ys = slice(max(dy, 0), h + min(dy, 0))
        yd = slice(max(-dy, 0), h + min(-dy, 0))
        xs = slice(max(dx, 0), w + min(dx, 0))
        xd = slice(max(-dx, 0), w + min(-dx, 0))
        nb[yd, xd] = ring[ys, xs]
        nl_[yd, xd] = lum[ys, xs]
        bad = was & nb & (nl_ > lum * 0.92 + 4) & (flum > lum)
        a[bad] = flat[bad]
        lum = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def prop_relief(cv):
    """Light and depth on a prop, before the outline goes on. Each whole
    object (not each piece of it) is lit down its left side and along its
    top, and turns into shade down its right side, the band following the
    object's own outline row by row so a barrel's shade curves with the
    barrel and a table's far leg stands in shadow. Pieces laid over others
    cast a short shadow down and right on what lies behind them, and the
    object darkens where it meets the ground."""
    lay = cv.layer
    rgba = cv.rgba
    solid = rgba[..., 3] >= 200
    h, w = lay.shape
    shade = np.zeros((h, w), bool)
    for dy, dx in ((1, 0), (1, 1), (0, 1), (2, 1), (1, 2)):
        front = np.full_like(lay, -1)
        front[dy:, dx:] = lay[:h - dy, :w - dx]
        fs = np.zeros_like(solid)
        fs[dy:, dx:] = solid[:h - dy, :w - dx]
        shade |= fs & (front > lay) & (lay >= 0)
    # The foot: the two lowest solid pixels of each column standing on the
    # ground row (not things that hang in the air).
    foot = np.zeros_like(solid)
    for x in range(w):
        ys = np.nonzero(solid[:, x])[0]
        if len(ys) and ys.max() >= cv.foot - 3:
            yb = ys.max()
            for k in range(2):
                if yb - k >= 0 and solid[yb - k, x]:
                    foot[yb - k, x] = True
    dn = _ramp_down()
    up = {v: k for k, v in dn.items()}
    lit = np.zeros_like(solid)
    dark = np.zeros_like(solid)
    deep = np.zeros_like(solid)
    try:
        from scipy import ndimage
        lab, n = ndimage.label(solid)
        objs = [lab == i for i in range(1, n + 1)]
    except ImportError:
        objs = [solid]
    for pm in objs:
        ys_, xs_ = np.nonzero(pm)
        if len(xs_) < 30:
            continue
        x0, x1, y0, y1 = xs_.min(), xs_.max(), ys_.min(), ys_.max()
        pw, ph = x1 - x0 + 1, y1 - y0 + 1
        if pw < 6 or ph < 6:
            continue
        bw = int(min(6, max(2, round(pw * 0.2))))
        bw2 = 1 if pw >= 10 else 0
        lw = int(min(3, max(1, round(pw * 0.1))))
        for y in range(y0, y1 + 1):
            row = np.nonzero(pm[y])[0]
            if not len(row):
                continue
            # Each run of the row (a table's two legs are two runs) gets
            # its own lit left edge; only the object's far right is shaded.
            runs = np.split(row, np.nonzero(np.diff(row) > 1)[0] + 1)
            r_end = row.max()
            a0 = max(r_end - bw + 1, runs[-1].min() + 1)
            dark[y, a0:r_end + 1] |= pm[y, a0:r_end + 1]
            if bw2 and r_end - runs[-1].min() >= 4:
                deep[y, r_end - bw2 + 1:r_end + 1] |= pm[y, r_end - bw2 + 1:r_end + 1]
            if y < y0 + ph * 0.8:
                st = runs[0].min()
                lit[y, st:st + lw] |= pm[y, st:st + lw]
        for x in range(x0, x1 + 1):
            col = np.nonzero(pm[:, x])[0]
            if len(col) and x < x0 + pw * 0.7:
                # The top catches the sky.
                lit[col.min():col.min() + 2, x] |= pm[col.min():col.min() + 2, x]
    lit &= ~dark & ~shade & ~foot
    for y, x in zip(*np.nonzero(lit)):
        c = tuple(int(q) for q in rgba[y, x, :3])
        if c in up:
            rgba[y, x, :3] = up[c]
    for y, x in zip(*np.nonzero((shade | foot | dark) & solid)):
        rgba[y, x, :3] = _darker(tuple(int(q) for q in rgba[y, x, :3]), dn)
    for y, x in zip(*np.nonzero(deep & solid)):
        rgba[y, x, :3] = _darker(tuple(int(q) for q in rgba[y, x, :3]), dn)


def _ramp_steps():
    """Every material ramp in the prop modules: colour -> one tone lighter."""
    global _UP
    if _UP is not None:
        return _UP
    up = {}
    mods = [sys.modules.get(m) for m in ("decor_own", "props_kit", "props_own", "decor_redraw")]
    for mod in mods:
        if mod is None:
            continue
        for v in list(vars(mod).values()):
            if isinstance(v, Mat):
                r = [tuple(int(c) for c in t[:3]) for t in v.r]
                for k in range(len(r) - 1):
                    up.setdefault(r[k], r[k + 1])
    _UP = up
    return up


def rim_light(cv):
    rgba = cv.rgba
    solid = rgba[..., 3] >= 200
    h, w = solid.shape
    edge = np.zeros_like(solid)
    pad = np.zeros((h + 2, w + 2), bool)
    pad[1:-1, 1:-1] = solid
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        edge |= solid & ~pad[1 + dy:h + 1 + dy, 1 + dx:w + 1 + dx]
    inner = solid & ~edge
    pe = np.zeros((h + 2, w + 2), bool)
    pe[1:-1, 1:-1] = edge
    lit = inner & (pe[0:h, 1:w + 1] | pe[1:h + 1, 0:w])          # outline above or to the left
    up = _ramp_steps()
    lum = lambda c: 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]
    ys, xs = np.nonzero(lit)
    for y, x in zip(ys, xs):
        c = tuple(int(v) for v in rgba[y, x, :3])
        n = up.get(c)
        if n is None:
            continue
        # Never a light pixel against a near-black outline (guide 5).
        ring = [rgba[yy, xx, :3] for yy, xx in ((y - 1, x), (y, x - 1), (y + 1, x), (y, x + 1))
                if 0 <= yy < h and 0 <= xx < w and edge[yy, xx]]
        if lum(n) > 70 and any(lum(r) < 30 for r in ring):
            continue
        rgba[y, x, :3] = n

FOOT = 61
CX = 32


class Mat:
    """A material: five tones, deepest first, and its outline."""

    def __init__(self, *hexes, out=None):
        self.r = R(*hexes)
        self.out = C(out) if out else darker(self.r[0], 0.8)

    def __getitem__(self, k):
        return self.r[k]


WOOD = Mat("4a2e1c", "6e4a2e", "8e6440", "ae8254", "cca474", out="2e1c12")
DARKWOOD = Mat("2e1e18", "45302a", "5e4236", "7a5846", "967058", out="1e1410")
PALEWOOD = Mat("6a5236", "8e7048", "ae8e5e", "c8aa76", "e0c896", out="3e2e1e")
STONE = Mat("3a3644", "56526a", "726e84", "9490a4", "b8b4c6", out="26232e")
PALESTONE = Mat("6a645c", "8e877c", "b0a998", "ccc6b4", "e6e0d0", out="453f38")
DARKSTONE = Mat("1e1c26", "2e2c38", "403e4c", "56546a", "6e6c84", out="15131b")
IRON = Mat("262a36", "3a4050", "56606e", "7c8696", "aab4c0", out="1a1d26")
GOLD = Mat("6a4410", "9a6a1a", "c8962a", "e8c04a", "fff090", out="4a2e0c")
COPPER = Mat("5a2a14", "8a4422", "b06634", "d08c4e", "eab47a", out="3e1c0e")
RED = Mat("4a1418", "741e22", "9e2e2c", "c4463a", "e07a5e", out="34100f")
GREEN = Mat("1e3424", "2c4c32", "3e6a40", "5a8a4e", "86ae66", out="142218")
BLUE = Mat("1e2a4a", "2c3e6a", "40588e", "5e7cb0", "8eaad0", out="141c34")
PURPLE = Mat("2e1a44", "462866", "64408a", "8662ae", "b08ed0", out="1e1030")
CLOTH = Mat("6a5a44", "8e7c60", "b0a080", "cec09e", "e8dcc0", out="463a2a")
STRAW = Mat("6a4c1e", "8e6a2a", "b48e3c", "d4b058", "ecd488", out="46320e")
SOIL = Mat("2a1e16", "3e2c20", "54402e", "6c543c", "86704e", out="1e160e")
LEAF = Mat("1e3b2d", "2f5a35", "48783a", "6b9a43", "a3c55c", out="15281e")
BONE = Mat("5c5242", "857a66", "ad9f86", "d2c6ac", "efe6d2", out="3e3628")
WATER = Mat("1e3a5a", "2a5478", "3c7298", "5c96b8", "a6d2e6", out="142a42")
GLOW = Mat("2a5a6a", "3e8a9a", "5ac0c8", "8ae6e6", "d8fff8", out="1e3e4a")
WAX = Mat("8a7a62", "b4a284", "d6c6a6", "ece0c4", "faf2e0", out="5e523e")
CLAY = Mat("5a2a1a", "8a4428", "b05e36", "cc7e4c", "e4a46c", out="3e1c10")
FUR = Mat("3e2a1c", "5e4230", "7e5c42", "9e7a58", "bea076", out="2a1c12")
SILK = Mat("1e3e3a", "2e5e56", "448a7a", "6ab4a0", "a8e0cc", out="142a28")


# ------------------------------------------------------------------ masks

def rect(cv, x0, y0, x1, y1):
    """Pixels x0..x1-1, y0..y1-1."""
    return (cv.XX >= x0) & (cv.XX < x1) & (cv.YY >= y0) & (cv.YY < y1)


def polym(cv, pts):
    img = Image.new("L", (cv.w, cv.h), 0)
    ImageDraw.Draw(img).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    return np.array(img) > 0


def ell(cv, cx, cy, rx, ry):
    return ellipse_mask(cv, cx, cy, rx, ry)


def paint(cv, mask, mat, tone, sep=True):
    """Fills mask in one tone of mat; with sep, a deep line where it lies
    over earlier parts so pieces stay readable."""
    if sep:
        separate(cv, mask, mat[0])
    cv.fill(mask, mat[tone], mat.out)
    return mask


def tint(cv, mask, colour):
    """Recolours pixels of an already-drawn part (seams, highlights)."""
    m = mask & (cv.rgba[..., 3] >= 200)
    cv.rgba[m] = colour
    return m


def px(cv, x, y, colour):
    x, y = int(x), int(y)
    if 0 <= x < cv.w and 0 <= y < cv.h:
        cv.rgba[y, x] = colour


def hline(cv, x0, x1, y, colour):
    for x in range(int(x0), int(x1)):
        px(cv, x, y, colour)


def vline(cv, x, y0, y1, colour):
    for y in range(int(y0), int(y1)):
        px(cv, x, y, colour)


# ------------------------------------------------------------------ solids

def box(cv, x0, x1, y0, top, front, mat, seams=0, vertical=False, side=2, lip=True, sep=True, top_mat=None):
    """A block seen from the front and a little above: a top face `top`
    rows deep (lit), then a front face `front` rows tall, shaded along its
    right side. Seams: planks or courses drawn on the front face."""
    tm = top_mat or mat
    t = rect(cv, x0, y0, x1, y0 + top)
    f = rect(cv, x0, y0 + top, x1, y0 + top + front)
    if sep:
        separate(cv, t | f, mat[0])
    if top > 0:
        cv.fill(t, tm[3], tm.out)
        hline(cv, x0, x1, y0, tm[4])
    cv.fill(f, mat[2], mat.out)
    if lip and top > 0:
        hline(cv, x0, x1, y0 + top, mat[4] if mat is not tm else mat[1])
    if side:
        tint(cv, rect(cv, x1 - side, y0 + top + 1, x1, y0 + top + front), mat[1])
    tint(cv, rect(cv, x0, y0 + top + front - 1, x1, y0 + top + front), mat[1])
    if seams:
        if vertical:
            step = (x1 - x0) / (seams + 1)
            for k in range(1, seams + 1):
                vline(cv, round(x0 + k * step), y0 + top + 1, y0 + top + front - 1, mat[0])
        else:
            step = front / (seams + 1)
            for k in range(1, seams + 1):
                hline(cv, x0 + 1, x1 - 1, round(y0 + top + k * step), mat[0])
    return t | f


def post(cv, x, y0, y1, w, mat, cap=True):
    """An upright square post, lit on its left."""
    m = rect(cv, x - w / 2, y0, x + w / 2, y1)
    paint(cv, m, mat, 2)
    tint(cv, rect(cv, x - w / 2, y0, x - w / 2 + 1, y1), mat[3])
    tint(cv, rect(cv, x + w / 2 - 1, y0, x + w / 2, y1), mat[1])
    if cap:
        hline(cv, x - w / 2, x + w / 2, y0, mat[4])
    return m


def log_post(cv, x, y0, y1, w, mat, point=False):
    """A round post or log standing up, with a rounded or sharpened top."""
    m = rect(cv, x - w / 2, y0 + (w / 2 if point else 1), x + w / 2, y1)
    if point:
        m |= polym(cv, [(x - w / 2, y0 + w / 2), (x, y0 - 1), (x + w / 2, y0 + w / 2)])
    else:
        m |= ell(cv, x, y0 + 1.5, w / 2, 1.8)
    separate(cv, m, mat[0])
    u = (cv.XX - x) / (w / 2)
    tone = np.where(u < -0.45, 3, np.where(u < 0.25, 2, 1))
    cv.shaded(m, tone, mat.r, mat.out)
    if not point:
        tint(cv, ell(cv, x, y0 + 1.5, w / 2 - 0.6, 1.2), mat[4])
    return m


def cylinder(cv, cx, top, bottom, rx, ry, mat, top_mat=None, open_top=False, hoops=(), hoop_mat=None, rim=True):
    """An upright drum seen a little from above: an elliptic top, a body
    lit on the left, dark on the right."""
    body = rect(cv, cx - rx, top, cx + rx, bottom) | ell(cv, cx, bottom, rx, ry)
    body &= ~ell(cv, cx, top, rx, ry) | (cv.YY > top)
    separate(cv, body | ell(cv, cx, top, rx, ry), mat[0])
    u = (cv.XX - cx) / rx
    tone = np.where(u < -0.62, 3, np.where(u < -0.3, 4, np.where(u < 0.3, 3, np.where(u < 0.7, 2, 1))))
    tone = np.where(cv.YY > bottom, np.minimum(tone, 2), tone)
    cv.shaded(body, tone, mat.r, mat.out)
    for hy in hoops:
        hm = hoop_mat or IRON
        band = body & (np.abs(cv.YY - (hy + ry * np.sqrt(np.clip(1 - u * u, 0, 1)) * 0.9)) < 1.0)
        tone2 = np.where(u < -0.3, 3, np.where(u < 0.4, 2, 1))
        cv.rgba[band] = np.array(hm.r)[tone2[band]]
    tm = top_mat or mat
    t = ell(cv, cx, top, rx, ry)
    if open_top:
        cv.fill(t, tm[0], tm.out)
        inner = ell(cv, cx, top + 0.5, rx - 1.6, ry - 1.2)
        cv.rgba[t & ~inner] = tm[3]
        cv.rgba[t & ~inner & (cv.YY > top)] = tm[2]
    else:
        cv.fill(t, tm[3], tm.out)
        if rim:
            cv.rgba[t & ~ell(cv, cx, top, rx - 1.2, ry - 0.8)] = tm[2]
            cv.rgba[t & ~ell(cv, cx, top, rx - 1.2, ry - 0.8) & (cv.XX < cx) & (cv.YY < top)] = tm[4]
    return body | t


def leg(cv, x, y0, y1, mat, w=2):
    m = rect(cv, x, y0, x + w, y1)
    paint(cv, m, mat, 1)
    tint(cv, rect(cv, x, y0, x + 1, y1), mat[2])
    return m


def bump(cv, cx, cy, rx, ry, mat, bias=0.0, sep=True):
    """A round lump lit from the upper left (stones, sacks, cushions)."""
    m = ell(cv, cx, cy, rx, ry)
    if sep:
        separate(cv, m, mat[0])
    t = lit_tone(cv, cx, cy, rx, ry, bias)
    t = np.clip(t, 1, 4)
    cv.shaded(m, t, mat.r, mat.out)
    return m


def shadow(cv, half, ry=2.6, cx=CX, alpha=60):
    """The prop's shadow on the ground: thrown down and to the right (light
    from the upper left), wider and deeper than the foot itself, with a
    dark core where the prop meets the ground."""
    cv.foot = FOOT
    room = min(half * 1.15 + 1, cv.w / 2 - 1 - abs(cx + 1 - cv.w / 2))
    cv.shadow(cx + 1, max(half, room), ry=max(ry * 1.3, 3.0), alpha=min(100, alpha + 25), contact=True)


def flame_off(cv):
    """Props are drawn unlit; fire is added in the game."""
    return cv


# ------------------------------------------------------------------ wood

def crate(cv):
    shadow(cv, 18)
    box(cv, 14, 50, 28, 9, 24, WOOD, seams=2)
    # A diagonal brace board across the front, framed by corner boards.
    for k in range(29):
        x, y = 17 + k * 30 / 29, 57 - k * 0.66 * 30 / 29
        for dy in range(3):
            px(cv, x, y - 1 + dy, WOOD[3] if dy == 0 else WOOD[2])
        px(cv, x, y + 2, WOOD[1])
    for x0, x1 in ((14, 18), (46, 50)):
        tint(cv, rect(cv, x0, 37, x1, 61), WOOD[3] if x0 < 30 else WOOD[2])
        vline(cv, x1 - 1, 37, 61, WOOD[1])
    hline(cv, 14, 50, 37, WOOD[4])
    for x in (16, 48):
        for y in (39, 58):
            px(cv, x, y, IRON[4])


def barrel(cv):
    shadow(cv, 15)
    cylinder(cv, CX, 27, 57, 14, 4.5, WOOD, hoops=(33, 50), hoop_mat=IRON)
    # Staves.
    for x in (24, 30, 36, 41):
        vline(cv, x, 31, 58 - (1 if x in (24, 41) else 0), WOOD[1])
    t = ell(cv, CX, 27, 12.6, 3.6)
    for x in (27, 32, 37):
        tint(cv, t & (np.abs(cv.XX - x - 0.5) < 0.5), WOOD[2])
    px(cv, 32, 27, DARKWOOD[1])
    px(cv, 33, 27, DARKWOOD[1])


def table(cv):
    shadow(cv, 20)
    for x in (13, 47):
        leg(cv, x, 40, 61, WOOD, w=4)
    box(cv, 10, 54, 30, 9, 4, WOOD)
    for x in (21, 32, 43):
        vline(cv, x, 31, 39, WOOD[2])
    # A cup and a loaf on top.
    bump(cv, 24, 33, 4, 2.4, CLAY)
    cylinder(cv, 40, 31, 34, 2, 1, PALESTONE)


def chair(cv):
    shadow(cv, 11)
    # Back, behind the seat.
    for x in (21, 41):
        post(cv, x + 1, 14, 46, 3, WOOD)
    for y in (18, 25, 32):
        paint(cv, rect(cv, 22, y, 42, y + 3), WOOD, 3)
        hline(cv, 22, 42, y, WOOD[4])
    for x in (21, 41):
        leg(cv, x, 48, 61, WOOD, w=3)
    box(cv, 19, 45, 40, 5, 4, WOOD)


def bench(cv):
    shadow(cv, 20)
    for x in (12, 49):
        leg(cv, x, 44, 61, WOOD, w=3)
    paint(cv, rect(cv, 14, 50, 50, 52), WOOD, 1)
    box(cv, 10, 54, 37, 6, 4, WOOD)
    vline(cv, 32, 38, 43, WOOD[2])


def stool(cv):
    shadow(cv, 10)
    for x, dy in ((22, 0), (39, 0), (30, -2)):
        leg(cv, x, 46 + dy, 61, WOOD, w=3)
    cylinder(cv, CX, 41, 45, 11, 3.6, WOOD)


def shelf(cv):
    shadow(cv, 21)
    box(cv, 11, 53, 6, 4, 54, WOOD, side=3)
    inner = rect(cv, 14, 13, 50, 58)
    tint(cv, inner, DARKWOOD[1])
    rnd = random.Random(14)
    colours = [RED, BLUE, GREEN, GOLD, PURPLE, CLOTH]
    for y in (13, 28, 43):
        # Books on each board, a gap here and there.
        x = 14
        while x < 49:
            w = rnd.choice((2, 3, 3, 4))
            if rnd.random() < 0.15:
                x += 3
                continue
            h = rnd.randrange(9, 13)
            m = rnd.choice(colours)
            paint(cv, rect(cv, x, y + 13 - h, min(x + w, 50), y + 13), m, 2, sep=False)
            vline(cv, x, y + 13 - h, y + 13, m[3])
            hline(cv, x, min(x + w, 50), y + 15 - h, m[4])
            x += w
        paint(cv, rect(cv, 13, y + 13, 51, y + 15), WOOD, 3, sep=False)
        hline(cv, 13, 51, y + 14, WOOD[1])


def cupboard(cv):
    shadow(cv, 20)
    box(cv, 12, 52, 8, 5, 48, WOOD, side=3)
    for x0 in (15, 33):
        m = rect(cv, x0, 17, x0 + 16, 52)
        tint(cv, m, WOOD[3])
        tint(cv, rect(cv, x0 + 2, 19, x0 + 14, 50), WOOD[2])
        hline(cv, x0, x0 + 16, 17, WOOD[4])
        vline(cv, x0 + 15, 17, 52, WOOD[1])
    for x in (29, 35):
        px(cv, x, 34, GOLD[4])
        px(cv, x, 35, GOLD[2])
    tint(cv, rect(cv, 12, 56, 52, 57), WOOD[1])


def dresser(cv):
    shadow(cv, 20)
    box(cv, 11, 53, 22, 6, 36, WOOD, side=3)
    for y in (30, 40, 50):
        tint(cv, rect(cv, 14, y, 50, y + 8), WOOD[3])
        hline(cv, 14, 50, y, WOOD[4])
        hline(cv, 14, 50, y + 8, WOOD[1])
        for x in (24, 40):
            px(cv, x, y + 4, GOLD[3])
            px(cv, x + 1, y + 4, GOLD[1])
    # A mirror on the back edge.
    m = ell(cv, CX, 13, 8, 9) & (cv.YY < 23)
    paint(cv, m, WOOD, 2)
    tint(cv, ell(cv, CX, 13, 6, 7) & (cv.YY < 23), BLUE[3])
    tint(cv, ell(cv, 29, 10, 2, 3), BLUE[4])


def fence(cv):
    shadow(cv, 21, ry=2.0, alpha=45)
    # Two rails running the whole tile so neighbours join, a chunky post
    # in the middle with a rounded head.
    for y in (39, 50):
        m = rect(cv, 10, y, 54, y + 5)
        paint(cv, m, WOOD, 2)
        hline(cv, 10, 54, y, WOOD[4])
        hline(cv, 10, 54, y + 1, WOOD[3])
        hline(cv, 10, 54, y + 4, WOOD[1])
        for x in (16, 45):
            px(cv, x, y + 2, WOOD[1])
            px(cv, x + 1, y + 2, WOOD[1])
    log_post(cv, CX, 30, 62, 9, WOOD)
    for y in (41, 52):
        px(cv, 30, y, IRON[3])


def palisade(cv):
    shadow(cv, 21, ry=2.2, alpha=50)
    tops = [26, 22, 27, 23, 25]
    for i, x in enumerate((14, 23, 32, 41, 50)):
        log_post(cv, x, tops[i], 62, 9, WOOD, point=True)
    paint(cv, rect(cv, 10, 44, 54, 48), DARKWOOD, 2)
    hline(cv, 10, 54, 44, DARKWOOD[4])


def signpost(cv):
    shadow(cv, 8)
    log_post(cv, CX, 22, 62, 5, WOOD)
    for (y, x0, x1, point) in ((26, 14, 48, 1), (36, 16, 46, -1)):
        tip = x1 if point > 0 else x0
        pts = [(x0 if point > 0 else x0 + 4, y), (x1 - 4 if point > 0 else x1, y), (x1 if point > 0 else x1, y + 3.5),
               (x1 - 4 if point > 0 else x1, y + 7), (x0 if point > 0 else x0 + 4, y + 7), (x0, y + 3.5)]
        if point > 0:
            pts = [(x0, y), (x1 - 4, y), (x1, y + 3.5), (x1 - 4, y + 7), (x0, y + 7)]
        else:
            pts = [(x0 + 4, y), (x1, y), (x1, y + 7), (x0 + 4, y + 7), (x0, y + 3.5)]
        m = polym(cv, pts)
        paint(cv, m, PALEWOOD, 3)
        tint(cv, m & (cv.YY < y + 1.5), PALEWOOD[4])
        tint(cv, m & (cv.YY > y + 6), PALEWOOD[1])
        for k in range(4):
            hline(cv, x0 + 7 + k * 6, x0 + 10 + k * 6, y + 3, PALEWOOD[1])
        _ = tip


def hay_bale(cv):
    shadow(cv, 20)
    box(cv, 12, 52, 31, 10, 20, STRAW)
    rnd = random.Random(44)
    # Straw lies along the bale in short strokes; tufts stick out of the ends.
    for _ in range(26):
        x, y = rnd.randrange(14, 48), rnd.randrange(32, 59)
        n = rnd.randrange(3, 6)
        hline(cv, x, x + n, y, STRAW[1] if y > 41 else STRAW[4])
    for y in (34, 44, 52):
        px(cv, 11, y, STRAW[3])
        px(cv, 52, y + 2, STRAW[2])
    # Two bands of twine.
    for x in (22, 40):
        tint(cv, rect(cv, x, 31, x + 2, 41), WOOD[3])
        tint(cv, rect(cv, x, 41, x + 2, 61), WOOD[1])


def grain_sacks(cv):
    shadow(cv, 20)
    SACK = Mat("4e3a24", "6e5434", "8e7048", "ae8e5e", "c8aa7a", out="33261a")
    for cx, cy in ((21, 49), (43, 49), (32, 40)):
        body = polym(cv, [(cx - 9, cy + 11), (cx - 10, cy), (cx - 7, cy - 8), (cx - 3, cy - 10), (cx + 3, cy - 10),
                          (cx + 7, cy - 8), (cx + 10, cy), (cx + 9, cy + 11)])
        separate(cv, body, SACK[0])
        cv.shaded(body, np.clip(lit_tone(cv, cx, cy, 10, 11, 0.15), 1, 4), SACK.r, SACK.out)
        neck = polym(cv, [(cx - 3, cy - 10), (cx - 4, cy - 15), (cx + 4, cy - 15), (cx + 3, cy - 10)])
        paint(cv, neck, SACK, 3)
        hline(cv, cx - 3, cx + 4, cy - 11, STRAW[1])
        hline(cv, cx - 3, cx + 4, cy - 12, STRAW[3])
        px(cv, cx + 1, cy + 3, SACK[1])
        px(cv, cx + 2, cy + 3, SACK[1])
    for x, y in ((29, 26), (32, 25), (35, 26)):
        px(cv, x, y, STRAW[4])


def firewood(cv):
    shadow(cv, 20)
    logs = [(16, 56), (27, 56), (38, 56), (49, 56), (21, 48), (32, 48), (43, 48), (27, 40), (38, 40)]
    for x, y in logs:
        bump(cv, x, y, 5.5, 4.4, WOOD)
        tint(cv, ell(cv, x - 0.5, y - 0.4, 3.4, 2.6), PALEWOOD[3])
        tint(cv, ell(cv, x - 0.5, y - 0.4, 1.4, 1.0), PALEWOOD[1])
    m = rect(cv, 51, 36, 54, 44)
    paint(cv, m, IRON, 2)


def well(cv):
    shadow(cv, 21)
    # Stone ring, water in it, a little roof on two posts.
    ring = cylinder(cv, CX, 41, 56, 20, 7, STONE, open_top=True)
    tint(cv, ell(cv, CX, 41.6, 16.6, 4.6), WATER[1])
    tint(cv, ell(cv, 28, 41, 5, 1.4), WATER[2])
    for y in (47, 53):
        for x in range(14, 52, 8):
            px(cv, x + (y // 6) % 2 * 4, y, STONE[1])
    _ = ring
    for x in (14, 50):
        post(cv, x, 14, 46, 4, WOOD)
    hline(cv, 16, 48, 22, WOOD[1])
    paint(cv, rect(cv, 16, 21, 48, 24), WOOD, 2)
    cylinder(cv, CX, 24, 30, 1.2, 0.6, IRON)
    roof = polym(cv, [(8, 18), (32, 5), (56, 18), (52, 20), (12, 20)])
    paint(cv, roof, RED, 2)
    tint(cv, roof & (cv.YY < 12), RED[3])
    for k in range(5):
        tint(cv, roof & (np.abs(cv.YY - (8 + k * 3)) < 0.5), RED[1])


def plant_pot(cv):
    shadow(cv, 12)
    cylinder(cv, CX, 44, 58, 12, 3.6, CLAY, open_top=False, top_mat=SOIL, rim=False)
    hline(cv, 21, 44, 47, CLAY[4])
    for cx, cy, rx, ry in ((24, 36, 7, 6), (40, 35, 7, 6), (32, 28, 8, 7), (32, 39, 8, 5)):
        bump(cv, cx, cy, rx, ry, LEAF)
    for x, y in ((29, 26), (35, 33), (23, 34)):
        px(cv, x, y, LEAF[4])
        px(cv, x + 1, y, LEAF[4])


def flower_bed(cv):
    shadow(cv, 21, ry=2)
    box(cv, 10, 54, 44, 8, 9, WOOD, top_mat=SOIL)
    rnd = random.Random(45)
    for x in range(13, 52, 5):
        y = 46 + rnd.randrange(-1, 2)
        bump(cv, x + 1, y, 3, 3, LEAF, sep=False)
    for i, x in enumerate(range(14, 52, 6)):
        m = [RED, GOLD, PURPLE][i % 3]
        y = 42 + rnd.randrange(-2, 3)
        bump(cv, x, y, 2.2, 2.0, m, sep=False)
        px(cv, x, y, GOLD[4] if m is not GOLD else m[4])


def anvil(cv):
    shadow(cv, 16)
    # Wooden block, iron anvil with a horn on the left.
    cylinder(cv, CX, 46, 58, 10, 3.4, WOOD)
    box(cv, 26, 38, 38, 0, 9, IRON, lip=False)
    top = polym(cv, [(12, 31), (22, 29), (48, 29), (48, 36), (24, 36), (16, 33)])
    paint(cv, top, IRON, 2)
    tint(cv, top & (cv.YY < 31), IRON[4])
    tint(cv, top & (cv.YY >= 34), IRON[1])
    box(cv, 22, 42, 36, 0, 3, IRON, lip=False, sep=False)


def statue(cv):
    shadow(cv, 16)
    box(cv, 15, 49, 49, 4, 9, STONE, side=3)
    # A robed warden resting both hands on a sword held point down.
    robe = polym(cv, [(21, 49), (24, 27), (28, 24), (36, 24), (40, 27), (43, 49)])
    paint(cv, robe, PALESTONE, 2)
    tint(cv, robe & (cv.XX < 28), PALESTONE[3])
    tint(cv, robe & (cv.XX > 38), PALESTONE[1])
    for x, y0 in ((27, 36), (37, 38)):
        vline(cv, x, y0, 49, PALESTONE[1])
    blade = rect(cv, 31, 33, 33, 48)
    paint(cv, blade, PALESTONE, 4)
    vline(cv, 32, 33, 48, PALESTONE[2])
    paint(cv, rect(cv, 27, 31, 37, 33), PALESTONE, 3)
    hands = ell(cv, CX, 29, 4, 2.4)
    paint(cv, hands, PALESTONE, 3)
    head = ell(cv, CX, 17, 5.5, 6.5)
    paint(cv, head, PALESTONE, 3)
    tint(cv, ell(cv, 30, 15, 2.5, 3), PALESTONE[4])
    tint(cv, head & (cv.XX > 35), PALESTONE[1])
    hline(cv, 29, 32, 18, PALESTONE[1])
    tint(cv, rect(cv, 26, 10, 38, 12) & ell(cv, CX, 13, 7, 4), PALESTONE[2])


PROPS = {
    "crate": crate, "barrel": barrel, "table": table, "chair": chair, "bench": bench, "stool": stool,
    "shelf": shelf, "cupboard": cupboard, "dresser": dresser, "fence": fence, "palisade": palisade,
    "signpost": signpost, "hay_bale": hay_bale, "grain_sacks": grain_sacks, "firewood": firewood,
    "well": well, "plant_pot": plant_pot, "flower_bed": flower_bed, "anvil": anvil, "statue": statue,
}

# ------------------------------------------------------------------ fire
# Drawn unlit; LIT paints a still flame for the build palette's icons.
LIT = False
FLAME = Mat("8a2a12", "d84a1e", "f08a2e", "ffc860", "fff0b0", out="6a1a0c")


def still_flame(cv, x, base, h, w):
    if not LIT:
        return
    m = polym(cv, [(x - w / 2, base), (x - w / 3, base - h * 0.5), (x, base - h), (x + w / 3, base - h * 0.5), (x + w / 2, base)])
    cv.fill(m, FLAME[2], FLAME.out)
    tint(cv, polym(cv, [(x - w / 4, base), (x, base - h * 0.6), (x + w / 4, base)]), FLAME[3])
    tint(cv, rect(cv, x - 1, base - h * 0.3, x + 1, base), FLAME[4])


def brazier(cv):
    shadow(cv, 14)
    # Three iron legs, a wide bowl whose rim sits at row 29 with coals in it.
    for x0, x1 in ((22, 16), (42, 48), (32, 32)):
        for k in range(26):
            px(cv, x0 + (x1 - x0) * k / 25, 34 + k, IRON[1])
            px(cv, x0 + (x1 - x0) * k / 25 + 1, 34 + k, IRON[2])
    bowl = polym(cv, [(16, 29), (48, 29), (44, 37), (38, 40), (26, 40), (20, 37)])
    paint(cv, bowl, IRON, 2)
    tint(cv, bowl & (cv.XX < 26), IRON[3])
    tint(cv, bowl & (cv.XX > 41), IRON[1])
    hline(cv, 18, 46, 32, IRON[1])
    coal = ell(cv, CX, 29, 16, 3.2)
    paint(cv, coal, DARKSTONE, 1)
    for x, y in ((24, 29), (30, 28), (36, 30), (40, 28), (28, 30)):
        px(cv, x, y, C("8a2a12"))
    tint(cv, coal & ~ell(cv, CX, 29, 14.8, 2.2), IRON[3])
    for x in (24, 32, 40):
        still_flame(cv, x, 30, 12 if x == 32 else 7, 9 if x == 32 else 6)


def lantern(cv):
    shadow(cv, 8)
    log_post(cv, CX, 28, 62, 5, DARKWOOD)
    # A lantern on the post: iron cap, glass box (26..38 x 13..26), base.
    cap = polym(cv, [(25, 13), (32, 6), (39, 13)])
    paint(cv, cap, IRON, 2)
    tint(cv, cap & (cv.XX < 31), IRON[3])
    paint(cv, rect(cv, 30, 3, 34, 6), IRON, 1)
    glass = rect(cv, 26, 13, 39, 27)
    paint(cv, glass, GOLD, 1)
    tint(cv, rect(cv, 28, 15, 37, 26), C("5a4a2e"))
    tint(cv, rect(cv, 28, 15, 30, 20), C("8a7a5a"))
    for x in (26, 32, 38):
        vline(cv, x, 13, 27, IRON[1])
    hline(cv, 26, 39, 13, IRON[3])
    paint(cv, rect(cv, 25, 27, 40, 30), IRON, 2)
    hline(cv, 25, 40, 27, IRON[3])
    tint(cv, rect(cv, 31, 22, 33, 25), WAX[3])
    still_flame(cv, 32, 24, 7, 4)


def candles(cv):
    shadow(cv, 15, ry=2)
    dish = ell(cv, CX, 56, 15, 4)
    paint(cv, dish, COPPER, 2)
    tint(cv, ell(cv, CX, 55, 13, 2.8), COPPER[3])
    # Four candles, their wicks where the game lights them.
    for x, top, w in ((31, 34, 5), (24, 40, 5), (38, 42, 5), (28, 45, 4)):
        body = rect(cv, x - w // 2, top, x - w // 2 + w, 56) | ell(cv, x, top, w / 2, 1.2)
        paint(cv, body, WAX, 3)
        vline(cv, x - w // 2, top, 56, WAX[4])
        vline(cv, x - w // 2 + w - 1, top, 56, WAX[1])
        px(cv, x, top - 1, DARKWOOD[1])
        px(cv, x - w // 2 + 1, top + 3, WAX[4])
        px(cv, x - w // 2 + 1, top + 4, WAX[4])
        still_flame(cv, x, top - 1, 6, 4)


def torch(cv):
    shadow(cv, 6)
    log_post(cv, CX, 24, 62, 4, WOOD)
    # The head: cloth wrapped round the top, burnt dark at row 21.
    head = rect(cv, 28, 21, 37, 30) | ell(cv, 32.5, 21, 4.5, 1.6)
    paint(cv, head, CLOTH, 1)
    for y in (23, 26, 29):
        hline(cv, 28, 37, y, CLOTH[3])
    tint(cv, ell(cv, 32.5, 21, 4.0, 1.2), DARKSTONE[1])
    still_flame(cv, 32, 21, 13, 8)


def wall_torch(cv):
    # A torch in an iron sconce on a wall: the cup's lip at row 16.
    plate = polym(cv, [(28, 30), (37, 30), (38, 40), (32, 44), (27, 40)])
    paint(cv, plate, IRON, 2)
    tint(cv, plate & (cv.XX < 30), IRON[3])
    tint(cv, plate & (cv.XX > 35), IRON[1])
    px(cv, 32, 36, IRON[0])
    stick = polym(cv, [(30, 21), (35, 21), (34, 33), (31, 33)])
    paint(cv, stick, WOOD, 2)
    tint(cv, stick & (cv.XX < 32), WOOD[3])
    paint(cv, rect(cv, 29, 30, 36, 32), IRON, 3)
    cup = polym(cv, [(27, 16), (38, 16), (36, 22), (29, 22)])
    paint(cv, cup, IRON, 2)
    tint(cv, cup & (cv.XX < 31), IRON[3])
    hline(cv, 27, 38, 16, IRON[4])
    tint(cv, ell(cv, 32.5, 16, 4.5, 1.2), CLOTH[1])
    still_flame(cv, 32, 15, 11, 7)


def fireplace(cv):
    shadow(cv, 21)
    # A stone hearth: mantel at row 20 with two candles (x 16 and 50), the
    # opening 18..46 x 40..60 holding logs on ash.
    body = box(cv, 10, 54, 20, 4, 41, STONE, side=3)
    for y in range(28, 61, 6):
        off = (y // 6) % 2 * 5
        hline(cv, 11, 53, y, STONE[1])
        for x in range(12 + off, 53, 10):
            vline(cv, x, y - 5, y, STONE[1])
    _ = body
    hole = polym(cv, [(18, 61), (18, 44), (22, 39), (42, 39), (46, 44), (46, 61)])
    cv.rgba[hole] = DARKSTONE[0]
    tint(cv, hole & (cv.YY > 57), C("3e3430"))
    arch = hole & ~polym(cv, [(19, 61), (19, 45), (23, 40), (41, 40), (45, 45), (45, 61)])
    tint(cv, arch, STONE[4])
    for x, y in ((26, 56), (38, 56), (32, 54)):
        bump(cv, x, y, 5, 2.2, WOOD, sep=False)
    box(cv, 8, 56, 17, 3, 4, PALESTONE)
    for x in (16, 50):
        paint(cv, rect(cv, x - 1, 15, x + 2, 20), WAX, 3)
        px(cv, x, 14, DARKWOOD[1])
        still_flame(cv, x, 14, 5, 3)
    if LIT:
        still_flame(cv, 32, 57, 16, 18)


# ------------------------------------------------------------------ stone

def _stone_body(cv, pts, mat, light_x):
    m = polym(cv, pts)
    paint(cv, m, mat, 2)
    tint(cv, m & (cv.XX < light_x), mat[3])
    ys, xs = np.nonzero(m)
    for y in range(ys.min(), ys.max() + 1):
        row = xs[ys == y]
        if len(row):
            px(cv, row.max(), y, mat[1])
            px(cv, row.max() - 1, y, mat[1])
            px(cv, row.min(), y, mat[4] if y < ys.min() + (ys.max() - ys.min()) * 0.7 else mat[3])
    return m


def standing_stone(cv):
    shadow(cv, 15)
    _stone_body(cv, [(19, 61), (20, 24), (24, 10), (33, 6), (41, 11), (45, 26), (45, 61)], STONE, 28)
    for x, y in ((30, 30), (36, 44)):
        hline(cv, x, x + 4, y, STONE[1])
    for x, y in ((22, 50), (24, 57), (40, 54)):
        bump(cv, x, y, 3, 2, GREEN, sep=False)


def menhir(cv):
    shadow(cv, 12)
    _stone_body(cv, [(22, 61), (23, 18), (27, 7), (35, 5), (40, 14), (42, 61)], PALESTONE, 29)
    vline(cv, 31, 22, 40, PALESTONE[1])
    for x, y in ((24, 52), (38, 57)):
        bump(cv, x, y, 3, 2, GREEN, sep=False)


def obelisk(cv):
    shadow(cv, 14)
    box(cv, 19, 45, 54, 3, 6, STONE)
    m = _stone_body(cv, [(23, 54), (26, 12), (32, 3), (38, 12), (41, 54)], DARKSTONE, 31)
    _ = m
    for y in range(16, 50, 7):
        paint(cv, rect(cv, 30, y, 34, y + 3), GLOW, 3, sep=False)
        px(cv, 30, y, GLOW[4])


def carved_pillar(cv):
    shadow(cv, 15)
    box(cv, 17, 47, 54, 3, 7, STONE)
    cylinder(cv, CX, 13, 54, 10, 2.5, PALESTONE)
    for x in (27, 32, 37):
        vline(cv, x, 15, 54, PALESTONE[1])
    box(cv, 18, 46, 7, 3, 5, STONE)


def rune_stele(cv):
    shadow(cv, 14)
    _stone_body(cv, [(20, 61), (20, 16), (24, 9), (40, 9), (44, 16), (44, 61)], STONE, 26)
    for i, y in enumerate(range(18, 54, 9)):
        x = 27 + (i % 2) * 6
        hline(cv, x, x + 6, y, PURPLE[3])
        vline(cv, x + 3, y - 3, y + 4, PURPLE[3])
        px(cv, x + 3, y, PURPLE[4])


def gravestone(cv):
    shadow(cv, 14)
    m = polym(cv, [(20, 61), (20, 20), (24, 12), (32, 9), (40, 12), (44, 20), (44, 61)])
    _stone_body(cv, [(20, 61), (20, 20), (24, 12), (32, 9), (40, 12), (44, 20), (44, 61)], STONE, 26)
    _ = m
    tint(cv, rect(cv, 31, 18, 33, 34), STONE[1])
    tint(cv, rect(cv, 26, 23, 38, 25), STONE[1])
    mound = ell(cv, CX, 60, 18, 4) & (cv.YY < 62)
    paint(cv, mound, GREEN, 2)
    tint(cv, mound & (cv.YY < 58), GREEN[3])
    for x in (20, 26, 40, 45):
        px(cv, x, 56, GREEN[4])


def stone_shard(cv):
    shadow(cv, 14)
    for pts, mat, lx in (([(26, 61), (22, 30), (30, 6), (37, 24), (38, 61)], DARKSTONE, 28),
                         ([(36, 61), (40, 38), (47, 30), (48, 61)], DARKSTONE, 41),
                         ([(16, 61), (17, 46), (22, 40), (26, 61)], DARKSTONE, 20)):
        _stone_body(cv, pts, mat, lx)
    for x, y in ((29, 20), (31, 34), (43, 44), (20, 52)):
        paint(cv, rect(cv, x, y, x + 2, y + 2), GOLD, 4, sep=False)


def stone_pedestal(cv):
    shadow(cv, 18)
    box(cv, 12, 52, 52, 3, 7, STONE)
    box(cv, 19, 45, 27, 4, 25, STONE, side=3)
    box(cv, 14, 50, 16, 6, 7, PALESTONE)


def chime_stone(cv):
    shadow(cv, 20)
    for x in (12, 50):
        post(cv, x + 1, 12, 62, 3, WOOD)
    paint(cv, rect(cv, 10, 9, 54, 13), WOOD, 3)
    hline(cv, 10, 54, 9, WOOD[4])
    hline(cv, 10, 54, 12, WOOD[1])
    for x in (24, 40):
        vline(cv, x, 13, 20, CLOTH[3])
    slab = polym(cv, [(19, 20), (45, 20), (46, 44), (32, 48), (18, 44)])
    _stone_body(cv, [(19, 20), (45, 20), (46, 44), (32, 48), (18, 44)], BLUE, 25)
    _ = slab
    tint(cv, rect(cv, 31, 26, 33, 40), GLOW[4])
    tint(cv, rect(cv, 27, 32, 37, 34), GLOW[4])
    vline(cv, 49, 28, 44, CLOTH[3])
    bump(cv, 49, 47, 3, 3, WOOD)


def answer_tablet(cv):
    shadow(cv, 18)
    box(cv, 24, 40, 44, 0, 17, STONE, lip=False)
    top = polym(cv, [(12, 38), (16, 18), (48, 18), (52, 38)])
    paint(cv, top, PALESTONE, 3)
    hline(cv, 16, 48, 18, PALESTONE[4])
    box(cv, 12, 52, 38, 0, 4, PALESTONE, lip=False, sep=False)
    for y in range(22, 36, 4):
        for x in range(18 + (y % 8 == 2) * 3, 47, 7):
            hline(cv, x, x + 4, y, PALESTONE[1])


def fountain(cv):
    shadow(cv, 21)
    cylinder(cv, CX, 44, 56, 21, 6, STONE, open_top=True)
    tint(cv, ell(cv, CX, 44.6, 17.6, 3.8), WATER[2])
    tint(cv, ell(cv, 25, 44, 5, 1.2), WATER[4])
    cylinder(cv, CX, 30, 44, 3, 1.2, STONE)
    cylinder(cv, CX, 28, 32, 10, 3, STONE, open_top=True)
    tint(cv, ell(cv, CX, 28.5, 7.6, 1.8), WATER[3])
    cylinder(cv, CX, 20, 28, 1.6, 0.8, STONE)
    for k, (dx, dy) in enumerate(((-1, -3), (0, -4), (1, -3), (-2, -1), (2, -1))):
        px(cv, CX + dx, 20 + dy, WATER[4])
    for x in (20, 26, 39, 44):
        px(cv, x, 33 + (x % 3), WATER[4])


def stone_planter(cv):
    shadow(cv, 21)
    box(cv, 10, 54, 40, 6, 21, STONE, side=3, top_mat=SOIL)
    for y in (47, 54):
        hline(cv, 11, 53, y, STONE[1])
    for x in (21, 32, 43):
        vline(cv, x + (x % 2) * 2, 47, 54, STONE[1])
    for cx, cy, rx, ry in ((18, 36, 8, 7), (46, 36, 8, 7), (32, 28, 11, 10), (25, 38, 7, 5), (40, 39, 7, 5)):
        bump(cv, cx, cy, rx, ry, LEAF)
    for x, y in ((28, 22), (35, 26), (18, 31), (44, 32)):
        hline(cv, x, x + 2, y, LEAF[4])


def rubble(cv):
    for x, y, w, h in ((22, 30, 10, 6), (40, 34, 8, 5), (16, 44, 7, 5), (32, 46, 9, 6), (46, 46, 5, 4)):
        box(cv, x - w, x + w, y - h, 4, h * 2 - 4, STONE)
        px(cv, x - w, y - h, (0, 0, 0, 0))
        px(cv, x + w - 1, y - h + 4 + h * 2 - 5, (0, 0, 0, 0))
    for x, y in ((28, 40), (12, 36), (50, 28), (38, 52)):
        bump(cv, x, y, 2, 1.5, STONE, sep=False)


def floor(cv):
    # Fills its tile (10..53): four slabs, joints on the tile's own edges
    # only on two sides so neighbours share one joint.
    m = rect(cv, 10, 10, 54, 54)
    cv.fill(m, STONE[2], STONE.out)
    rnd = random.Random(4)
    for (x0, y0, x1, y1) in ((10, 10, 31, 31), (32, 10, 54, 31), (10, 32, 23, 54), (24, 32, 54, 54)):
        tone = STONE[2] if rnd.random() < 0.6 else STONE[3]
        tint(cv, rect(cv, x0, y0, x1, y1), tone)
        hline(cv, x0, x1, y0, STONE[4] if tone == STONE[2] else C("c4c0cc"))
        vline(cv, x1 - 1, y0, y1, STONE[1])
        hline(cv, x0, x1, y1 - 1, STONE[1])
        tint(cv, rect(cv, x0 + 5, y0 + 5, x0 + 11, y0 + 8), STONE[3] if tone == STONE[2] else STONE[2])


def soil(cv):
    # Tilled earth filling its tile: four ridges, lit on top.
    m = rect(cv, 10, 10, 54, 54)
    cv.fill(m, SOIL[1], SOIL.out)
    for k, y in enumerate(range(10, 54, 11)):
        tint(cv, rect(cv, 10, y + 1, 54, y + 9), SOIL[2])
        tint(cv, rect(cv, 10, y + 1, 54, y + 3), SOIL[3])
        tint(cv, rect(cv, 10, y + 9, 54, y + 11), SOIL[0])
        for x in range(13 + k * 3, 52, 9):
            hline(cv, x, x + 2, y + 5, SOIL[1])


def spike_trap(cv):
    box(cv, 10, 54, 20, 22, 4, IRON)
    tint(cv, rect(cv, 12, 22, 52, 40), IRON[1])
    for y in (25, 32):
        for x in range(15 + (y == 32) * 4, 50, 8):
            m = polym(cv, [(x - 2, y + 4), (x, y - 3), (x + 2, y + 4)])
            paint(cv, m, IRON, 3, sep=False)
            vline(cv, x + 1, y, y + 4, IRON[1])
            px(cv, x, y - 3, IRON[4])


def bone_pile(cv):
    for (a, b) in (((14, 40), (34, 34)), ((28, 44), (50, 40)), ((18, 30), (36, 42))):
        path = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 20)]
        tube(cv, path, 3, 3, BONE.r, BONE.out)
        for e in (a, b):
            bump(cv, e[0], e[1], 2.2, 2.2, BONE, sep=False)
    skull = ell(cv, 40, 28, 7, 6)
    bump(cv, 40, 28, 7, 6, BONE)
    paint(cv, rect(cv, 36, 32, 44, 36), BONE, 2)
    for x in (37, 42):
        tint(cv, rect(cv, x, 27, x + 3, 30), BONE[0])
    for x in (38, 40, 42):
        px(cv, x, 34, BONE[0])
    _ = skull


def rug(cv):
    m = rect(cv, 10, 26, 54, 38)
    cv.fill(m, RED[2], RED.out)
    tint(cv, rect(cv, 12, 28, 52, 36), RED[1])
    tint(cv, rect(cv, 14, 29, 50, 35), GOLD[2])
    tint(cv, rect(cv, 16, 30, 48, 34), RED[2])
    tint(cv, polym(cv, [(26, 32), (32, 29.5), (38, 32), (32, 34.5)]), GOLD[3])
    for x in range(11, 54, 2):
        px(cv, x, 26, RED[3])


def pelt_rug(cv):
    m = polym(cv, [(12, 24), (20, 20), (28, 22), (36, 20), (44, 21), (52, 25), (48, 32), (53, 40),
                   (46, 46), (38, 44), (30, 46), (22, 44), (14, 46), (11, 38), (15, 32)])
    cv.fill(m, FUR[2], FUR.out)
    tint(cv, ell(cv, 32, 33, 15, 8), FUR[3])
    tint(cv, ell(cv, 30, 31, 9, 4), FUR[4])
    for x, y in ((18, 28), (42, 29), (22, 40), (40, 40)):
        hline(cv, x, x + 3, y, FUR[1])


# ------------------------------------------------------------------ village

def banner(cv):
    shadow(cv, 6)
    log_post(cv, CX, 4, 62, 4, DARKWOOD)
    paint(cv, rect(cv, 21, 7, 44, 10), DARKWOOD, 3)
    cloth = polym(cv, [(22, 10), (43, 10), (43, 38), (32, 44), (22, 38)])
    paint(cv, cloth, RED, 2)
    tint(cv, cloth & (cv.XX < 26), RED[3])
    tint(cv, cloth & (cv.XX > 40), RED[1])
    tri = polym(cv, [(26, 18), (38, 18), (32, 30)])
    tint(cv, tri, GOLD[3])
    tint(cv, tri & (cv.YY > 25), GOLD[2])
    for x in (29, 35):
        vline(cv, x, 32, 40, RED[1])
    bump(cv, 32, 3, 2, 2, GOLD)


def stall(cv):
    shadow(cv, 26)
    for x in (8, 54):
        post(cv, x + 1, 12, 61, 4, WOOD)
    box(cv, 6, 58, 36, 7, 18, WOOD, seams=2)
    for k, x in enumerate(range(12, 54, 8)):
        bump(cv, x + 2, 37, 3.4, 2.6, [RED, GOLD, GREEN][k % 3], sep=False)
    awning = polym(cv, [(2, 22), (8, 8), (56, 8), (62, 22)])
    paint(cv, awning, CLOTH, 4)
    for k in range(8):
        x0 = 2 + k * 7.5
        stripe = awning & (cv.XX >= x0) & (cv.XX < x0 + 3.75)
        tint(cv, stripe, RED[2])
    for k in range(9):
        x = 2 + k * 7.5
        tint(cv, ell(cv, x + 3.7, 22, 3.8, 2.4) & (cv.YY >= 21), RED[1] if k % 2 == 0 else CLOTH[3])
    hline(cv, 8, 56, 8, CLOTH[4])


def tent(cv):
    shadow(cv, 30)
    body = polym(cv, [(2, 61), (32, 6), (62, 61)])
    paint(cv, body, CLOTH, 3)
    tint(cv, body & (cv.XX > 32), CLOTH[2])
    tint(cv, polym(cv, [(46, 61), (32, 6), (62, 61)]) & body, CLOTH[1])
    door = polym(cv, [(22, 61), (32, 30), (42, 61)])
    paint(cv, door, DARKWOOD, 1, sep=False)
    flap = polym(cv, [(22, 61), (32, 30), (28, 61)])
    tint(cv, flap, CLOTH[4])
    for k in range(10):
        px(cv, 32, 6 + k * 2.4, CLOTH[1])
    log_post(cv, 32, 1, 8, 2, WOOD)
    for x, y in ((6, 58), (58, 58)):
        bump(cv, x, y, 2, 2, WOOD, sep=False)


def cage(cv):
    shadow(cv, 16)
    box(cv, 14, 50, 54, 3, 5, DARKWOOD)
    dome = ell(cv, CX, 22, 16, 12) & (cv.YY < 22)
    paint(cv, dome, IRON, 2)
    tint(cv, dome & ~ell(cv, CX, 23, 14, 10), IRON[3])
    inner = rect(cv, 17, 22, 48, 54) | (ell(cv, CX, 23, 14, 10) & (cv.YY < 22))
    for x in range(17, 48, 5):
        vline(cv, x, 14 if abs(x - 32) < 10 else 18, 54, IRON[2])
        vline(cv, x + 1, 14 if abs(x - 32) < 10 else 18, 54, IRON[1])
        for y in range(14 if abs(x - 32) < 10 else 18, 54):
            cv.out[y, x] = IRON.out
            cv.out[y, x + 1] = IRON.out
    _ = inner
    paint(cv, rect(cv, 16, 22, 49, 24), IRON, 3, sep=False)
    paint(cv, rect(cv, 16, 38, 49, 40), IRON, 2, sep=False)
    bump(cv, CX, 9, 2.5, 2.5, IRON)


def scarecrow(cv):
    shadow(cv, 10)
    log_post(cv, CX, 20, 62, 4, WOOD)
    paint(cv, rect(cv, 12, 26, 52, 29), WOOD, 2)
    body = polym(cv, [(24, 26), (40, 26), (42, 46), (22, 46)])
    paint(cv, body, GREEN, 2)
    tint(cv, body & (cv.XX < 28), GREEN[3])
    for x in (14, 50):
        bump(cv, x, 28, 3, 3, STRAW)
    for x in (24, 30, 36, 40):
        vline(cv, x, 46, 50, STRAW[3])
    tint(cv, rect(cv, 28, 32, 34, 36), RED[2])
    head = bump(cv, CX, 18, 6, 6, CLOTH)
    _ = head
    for x in (29, 34):
        px(cv, x, 18, DARKWOOD[0])
    hline(cv, 29, 35, 21, DARKWOOD[1])
    hat = polym(cv, [(20, 14), (44, 14), (38, 11), (36, 4), (28, 4), (26, 11)])
    paint(cv, hat, STRAW, 3)
    hline(cv, 20, 44, 14, STRAW[1])
    hline(cv, 27, 37, 10, RED[2])


def cart(cv):
    shadow(cv, 22)
    box(cv, 12, 52, 31, 8, 14, WOOD, seams=1)
    for k, x in enumerate(range(16, 50, 8)):
        bump(cv, x + 2, 31, 4, 3, [GREEN, STRAW, CLAY][k % 3], sep=False)
    for cx in (18, 46):
        w = ell(cv, cx, 54, 7, 7)
        paint(cv, w, DARKWOOD, 2)
        tint(cv, w & ~ell(cv, cx, 54, 5.6, 5.6), WOOD[3])
        tint(cv, ell(cv, cx, 54, 1.6, 1.6), IRON[3])
        hline(cv, cx - 5, cx + 6, 54, WOOD[2])
        vline(cv, cx, 49, 60, WOOD[2])
    m = rect(cv, 52, 44, 58, 46)
    paint(cv, m, WOOD, 2)


def weapon_rack(cv):
    shadow(cv, 20)
    for x in (12, 51):
        post(cv, x + 1, 14, 62, 4, WOOD)
    for y in (20, 50):
        paint(cv, rect(cv, 12, y, 54, y + 3), WOOD, 3)
        hline(cv, 12, 54, y + 2, WOOD[1])
    # A sword, a spear and an axe leaning in it.
    tube(cv, [(22, 10 + k) for k in range(48)], 2, 2, IRON.r, IRON.out)
    paint(cv, rect(cv, 19, 40, 26, 42), GOLD, 3)
    paint(cv, rect(cv, 21, 42, 24, 50), DARKWOOD, 2)
    tube(cv, [(32, 6 + k) for k in range(54)], 2, 2, WOOD.r, WOOD.out)
    paint(cv, polym(cv, [(30, 11), (32, 3), (34, 11)]), IRON, 3)
    tube(cv, [(42, 16 + k) for k in range(44)], 2, 2, WOOD.r, WOOD.out)
    axe = polym(cv, [(43, 16), (49, 13), (50, 24), (43, 22)])
    paint(cv, axe, IRON, 3)
    vline(cv, 49, 14, 24, IRON[4])


def trophy_stand(cv):
    shadow(cv, 12)
    box(cv, 22, 42, 54, 3, 5, DARKWOOD)
    log_post(cv, CX, 22, 54, 4, WOOD)
    # A horned skull on top.
    for side in (-1, 1):
        path = bezier([(CX + side * 6, 14), (CX + side * 14, 12), (CX + side * 18, 4)], 20)
        tube(cv, path, 4, 1.5, BONE.r, BONE.out)
    bump(cv, CX, 15, 7, 6, BONE)
    paint(cv, rect(cv, 28, 19, 37, 24), BONE, 2)
    for x in (28, 34):
        tint(cv, rect(cv, x, 14, x + 3, 17), BONE[0])
    tint(cv, rect(cv, 31, 19, 33, 21), BONE[0])


def furnace(cv):
    shadow(cv, 20)
    body = box(cv, 12, 52, 22, 6, 39, STONE, side=3)
    _ = body
    for y in range(34, 60, 6):
        hline(cv, 13, 51, y, STONE[1])
        for x in range(14 + (y // 6) % 2 * 6, 51, 12):
            vline(cv, x, y - 5, y, STONE[1])
    hole = polym(cv, [(24, 60), (24, 47), (32, 42), (40, 47), (40, 60)])
    cv.rgba[hole] = DARKSTONE[0]
    tint(cv, hole & (cv.YY > 55), C("6a2410"))
    tint(cv, ell(cv, CX, 22, 9, 2.6) & rect(cv, 12, 18, 52, 26), DARKSTONE[0])
    cylinder(cv, 44, 6, 22, 4, 1.4, STONE)
    tint(cv, ell(cv, 44, 6, 2.6, 0.8), DARKSTONE[0])
    paint(cv, rect(cv, 6, 50, 12, 54), WOOD, 2)
    paint(cv, polym(cv, [(2, 44), (10, 46), (10, 58), (2, 54)]), FUR, 2)


def cauldron(cv):
    shadow(cv, 18)
    for x in (16, 47):
        for k in range(8):
            px(cv, x + (k / 3 if x > 30 else -k / 3), 52 + k, IRON[1])
    pot = ell(cv, CX, 46, 16, 12) & (cv.YY >= 36)
    paint(cv, pot, IRON, 2)
    tint(cv, pot & (cv.XX < 24), IRON[3])
    tint(cv, pot & (cv.XX > 42), IRON[1])
    rim = ell(cv, CX, 36, 16, 4)
    paint(cv, rim, IRON, 3)
    tint(cv, ell(cv, CX, 36.4, 13.4, 2.6), GREEN[3])
    tint(cv, ell(cv, 28, 36, 4, 1), GREEN[4])
    for x, y in ((36, 35), (24, 37)):
        px(cv, x, y, GREEN[4])
        px(cv, x + 1, y, GREEN[4])
    for k in range(4):
        bump(cv, 20 + k * 8, 60, 3.4, 2, DARKSTONE if k % 2 else STONE, sep=False)


def writing_desk(cv):
    shadow(cv, 20)
    for x in (12, 49):
        leg(cv, x, 40, 62, DARKWOOD, w=3)
    box(cv, 10, 54, 30, 8, 10, DARKWOOD)
    tint(cv, rect(cv, 20, 40, 44, 47), DARKWOOD[3])
    px(cv, 32, 43, GOLD[3])
    paper = polym(cv, [(17, 32), (31, 31), (32, 37), (18, 38)])
    paint(cv, paper, CLOTH, 4, sep=False)
    for y in (33, 35):
        hline(cv, 20, 29, y, CLOTH[1])
    cylinder(cv, 42, 31, 35, 2.6, 1.2, DARKSTONE)
    for k in range(8):
        px(cv, 44 + k * 0.4, 31 - k, CLOTH[4])


def herb_rack(cv):
    shadow(cv, 20)
    for x in (12, 51):
        post(cv, x + 1, 18, 62, 3, WOOD)
    paint(cv, rect(cv, 11, 19, 54, 22), WOOD, 3)
    hline(cv, 11, 54, 21, WOOD[1])
    rnd = random.Random(62)
    for k, x in enumerate(range(17, 50, 6)):
        mat = [GREEN, LEAF, PURPLE, STRAW][k % 4]
        vline(cv, x, 22, 25, CLOTH[3])
        h = rnd.randrange(12, 18)
        bunch = polym(cv, [(x - 3, 25), (x + 3, 25), (x + 1, 25 + h), (x - 1, 25 + h)])
        paint(cv, bunch, mat, 2)
        tint(cv, bunch & (cv.XX < x), mat[3])
        hline(cv, x - 2, x + 3, 26, CLOTH[2])
    box(cv, 14, 50, 52, 3, 6, WOOD)


def jar_shelf(cv):
    shadow(cv, 20)
    box(cv, 11, 53, 8, 4, 53, WOOD, side=3)
    tint(cv, rect(cv, 14, 15, 50, 58), DARKWOOD[1])
    rnd = random.Random(63)
    for y in (15, 30, 45):
        x = 15
        while x < 46:
            w = rnd.choice((5, 6, 7))
            mat = rnd.choice([GREEN, RED, BLUE, GOLD, CLAY])
            h = rnd.randrange(8, 12)
            jar = rect(cv, x, y + 13 - h, x + w, y + 13)
            paint(cv, jar, mat, 2, sep=False)
            vline(cv, x, y + 13 - h, y + 13, mat[4])
            paint(cv, rect(cv, x + 1, y + 11 - h, x + w - 1, y + 13 - h), CLOTH, 3, sep=False)
            x += w + 1
        paint(cv, rect(cv, 13, y + 13, 51, y + 15), WOOD, 3, sep=False)
        hline(cv, 13, 51, y + 14, WOOD[1])


def loom(cv):
    shadow(cv, 20)
    for x in (12, 50):
        post(cv, x + 1, 14, 62, 4, WOOD)
    for y in (16, 46):
        paint(cv, rect(cv, 12, y, 54, y + 3), WOOD, 3)
    cloth = rect(cv, 16, 19, 48, 40)
    paint(cv, cloth, BLUE, 2, sep=False)
    for y in range(21, 40, 4):
        hline(cv, 16, 48, y, BLUE[3])
    for x in range(17, 48, 3):
        vline(cv, x, 40, 46, CLOTH[4])
    tint(cv, rect(cv, 16, 30, 48, 32), GOLD[3])
    box(cv, 10, 54, 52, 3, 4, WOOD)


def spinning_wheel(cv):
    shadow(cv, 20)
    box(cv, 12, 48, 46, 4, 4, WOOD)
    for x in (14, 44):
        leg(cv, x, 54, 62, WOOD, w=3)
    wheel = ell(cv, 26, 30, 13, 13)
    hole = ell(cv, 26, 30, 11, 11)
    paint(cv, wheel & ~hole, WOOD, 3)
    for a in range(0, 360, 45):
        for r in range(2, 11):
            px(cv, 26 + r * math.cos(math.radians(a)), 30 + r * math.sin(math.radians(a)), WOOD[2])
    bump(cv, 26, 30, 2.4, 2.4, DARKWOOD)
    vline(cv, 26, 42, 46, WOOD[2])
    log_post(cv, 46, 26, 46, 3, WOOD)
    bump(cv, 46, 24, 4, 3.6, CLOTH)


def tool_rack(cv):
    shadow(cv, 20)
    box(cv, 11, 53, 18, 3, 44, PALEWOOD, seams=4, vertical=True, side=2)
    # A saw, a hammer, tongs and a sickle hanging on pegs.
    saw = polym(cv, [(15, 26), (27, 26), (27, 31), (15, 34)])
    paint(cv, saw, IRON, 3)
    for x in range(16, 27, 2):
        px(cv, x, 33 - (x - 15) * 0.25, IRON[1])
    paint(cv, rect(cv, 27, 25, 31, 30), WOOD, 2)
    tube(cv, [(36, 24 + k) for k in range(18)], 2, 2, WOOD.r, WOOD.out)
    paint(cv, rect(cv, 32, 22, 41, 26), IRON, 2)
    for x0 in (45, 48):
        tube(cv, [(x0 + (k / 6 if x0 > 46 else -k / 6), 24 + k) for k in range(20)], 1.6, 1.6, IRON.r, IRON.out)
    path = bezier([(18, 42), (16, 50), (24, 56), (30, 52)], 20)
    tube(cv, path, 2, 1, IRON.r, IRON.out)
    paint(cv, rect(cv, 17, 38, 20, 43), WOOD, 2)
    tube(cv, [(40, 40 + k) for k in range(18)], 2, 2, WOOD.r, WOOD.out)
    paint(cv, polym(cv, [(35, 40), (45, 40), (44, 44), (36, 44)]), IRON, 3)


def antler_mount(cv):
    shield = polym(cv, [(24, 26), (40, 26), (40, 42), (32, 50), (24, 42)])
    paint(cv, shield, DARKWOOD, 3)
    tint(cv, shield & ~polym(cv, [(26, 28), (38, 28), (38, 41), (32, 47), (26, 41)]), DARKWOOD[1])
    head = polym(cv, [(28, 30), (36, 30), (34, 42), (32, 45), (30, 42)])
    paint(cv, head, FUR, 3)
    for side in (-1, 1):
        main = bezier([(CX + side * 3, 30), (CX + side * 10, 24), (CX + side * 15, 10)], 24)
        tube(cv, main, 3, 2, BONE.r, BONE.out)
        for (t, ln) in ((0.45, 7), (0.7, 6)):
            x, y = main[int(t * 23)]
            tube(cv, [(x + side * k * 0.2, y - k) for k in range(ln)], 2, 1.4, BONE.r, BONE.out)
    for x in (30, 34):
        px(cv, x, 34, DARKWOOD[0])


def cradle(cv):
    shadow(cv, 20)
    for x in (14, 48):
        leg(cv, x, 50, 58, WOOD, w=3)
    rocker = bezier([(10, 56), (32, 62), (54, 56)], 30)
    tube(cv, rocker, 3, 3, WOOD.r, WOOD.out)
    box(cv, 12, 52, 28, 6, 22, WOOD, seams=2)
    tint(cv, rect(cv, 14, 29, 50, 33), CLOTH[3])
    bump(cv, 22, 30, 5, 3, CLOTH, sep=False)
    tint(cv, rect(cv, 28, 29, 50, 33), BLUE[3])
    hood = ell(cv, 16, 30, 6, 10) & (cv.YY < 36)
    paint(cv, hood, WOOD, 3)


def pots_rack(cv):
    shadow(cv, 20)
    for x in (12, 51):
        post(cv, x + 1, 18, 62, 3, WOOD)
    paint(cv, rect(cv, 11, 19, 54, 22), WOOD, 3)
    hline(cv, 11, 54, 21, WOOD[1])
    for x, r, mat in ((20, 6, COPPER), (33, 7, IRON), (46, 5, COPPER)):
        vline(cv, x, 22, 27, IRON[1])
        pot = ell(cv, x, 33 + r * 0.4, r, r) & (cv.YY >= 27)
        paint(cv, pot, mat, 2)
        tint(cv, pot & (cv.XX < x - r * 0.4), mat[3])
        tint(cv, pot & (cv.XX > x + r * 0.5), mat[1])
        hline(cv, x - r, x + r, 27, mat[4])
    box(cv, 14, 50, 52, 3, 6, WOOD)


def yarn_basket(cv):
    shadow(cv, 18)
    for cx, cy, mat in ((24, 36, RED), (36, 34, BLUE), (30, 30, GOLD), (40, 40, PURPLE), (22, 42, GREEN)):
        bump(cv, cx, cy, 6, 5.5, mat)
        for k in range(3):
            hline(cv, cx - 3, cx + 3, cy - 2 + k * 2, mat[1])
    tube(cv, [(40 + k * 0.6, 34 - k) for k in range(14)], 1.4, 1.2, IRON.r, IRON.out)
    basket = polym(cv, [(12, 40), (52, 40), (48, 60), (16, 60)])
    paint(cv, basket, STRAW, 2)
    for y in range(42, 60, 3):
        for x in range(14 + (y % 2) * 2, 50, 4):
            hline(cv, x, x + 2, y, STRAW[3])
    hline(cv, 12, 52, 40, STRAW[4])
    tint(cv, basket & (cv.XX > 46), STRAW[1])


def lever(cv):
    shadow(cv, 14)
    box(cv, 19, 45, 44, 6, 16, STONE)
    tint(cv, rect(cv, 24, 46, 40, 48), DARKSTONE[0])
    tube(cv, [(30 + k * 0.6, 47 - k) for k in range(24)], 3, 2, IRON.r, IRON.out)
    bump(cv, 44, 22, 4, 4, RED)


def hatch(cv):
    box(cv, 9, 55, 36, 0, 24, DARKWOOD, lip=False)
    for x0 in (12, 33):
        top = rect(cv, x0, 39, x0 + 19, 58)
        paint(cv, top, WOOD, 3, sep=False)
        for x in range(x0 + 4, x0 + 19, 5):
            vline(cv, x, 39, 58, WOOD[1])
        hline(cv, x0, x0 + 19, 39, WOOD[4])
        for y in (42, 54):
            tint(cv, rect(cv, x0, y, x0 + 19, y + 2), IRON[2])
            hline(cv, x0, x0 + 19, y, IRON[3])
    ring = ell(cv, CX, 48, 3.4, 2.4) & ~ell(cv, CX, 48, 1.6, 1.0)
    tint(cv, ring, IRON[3])


def horn_post(cv):
    shadow(cv, 10)
    log_post(cv, 24, 10, 62, 5, WOOD)
    paint(cv, rect(cv, 26, 17, 44, 20), DARKWOOD, 2)
    vline(cv, 40, 20, 27, CLOTH[3])
    horn = bezier([(26, 33), (36, 28), (48, 30), (54, 38)], 30)
    tube(cv, horn, 2.5, 7, BONE.r, BONE.out)
    paint(cv, rect(cv, 36, 27, 38, 32), GOLD, 3, sep=False)
    tint(cv, ell(cv, 54, 38, 1.8, 2.4), BONE[0])


def waystone(cv, lit=False):
    shadow(cv, 15)
    box(cv, 15, 49, 52, 4, 6, STONE)
    _stone_body(cv, [(20, 52), (21, 14), (26, 6), (38, 6), (43, 14), (44, 52)], STONE, 27)
    rune = [(32, 16), (32, 40), (26, 22), (38, 22), (27, 34), (37, 34)]
    for a, b in ((rune[0], rune[1]), (rune[2], rune[3]), (rune[4], rune[5])):
        n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
        for k in range(n):
            x = a[0] + (b[0] - a[0]) * k / max(n - 1, 1)
            y = a[1] + (b[1] - a[1]) * k / max(n - 1, 1)
            px(cv, x, y, GLOW[4] if lit else STONE[1])
            if lit:
                px(cv, x + 1, y, GLOW[3])


def waystone_lit(cv):
    waystone(cv, lit=True)


def cobweb(cv):
    # A web strung in a wall's top corner: threads fanning from the corner,
    # sagging rings between them.
    thread, light = C("c8c4d0"), C("eeeaf4")
    ox, oy = 52, 6
    angles = [math.radians(a) for a in (95, 118, 140, 162, 185)]
    for a in angles:
        for r in range(0, 17):
            px(cv, ox + r * math.cos(a), oy + r * math.sin(a) * 0.9 + 0.5, thread)
    for r in (5, 9, 13):
        for a0, a1 in zip(angles, angles[1:]):
            for t in np.linspace(0, 1, 10):
                a = a0 + (a1 - a0) * t
                sag = math.sin(t * math.pi) * 1.2
                px(cv, ox + (r - sag) * math.cos(a), oy + (r - sag) * math.sin(a) * 0.9 + 0.5, light if r == 9 else thread)


def wall_carving(cv):
    m = rect(cv, 17, 5, 48, 36)
    cv.fill(m, STONE[2], STONE.out)
    hline(cv, 17, 48, 5, STONE[4])
    tint(cv, rect(cv, 46, 6, 48, 36), STONE[1])
    tint(cv, ell(cv, CX, 20, 10, 10) & ~ell(cv, CX, 20, 8, 8), STONE[1])
    tint(cv, ell(cv, CX, 20, 8, 8) & ~ell(cv, CX, 20, 7, 7) & (cv.XX < 32), STONE[4])
    for a in range(0, 360, 60):
        for r in range(2, 7):
            px(cv, CX + r * math.cos(math.radians(a)), 20 + r * math.sin(math.radians(a)), STONE[1])


def chains(cv):
    for x0, y1 in ((24, 38), (40, 30)):
        for k, y in enumerate(range(3, y1, 4)):
            if k % 2:
                paint(cv, rect(cv, x0 - 1, y, x0 + 1, y + 4), IRON, 3)
            else:
                ring = rect(cv, x0 - 2, y, x0 + 2, y + 4) & ~rect(cv, x0 - 1, y + 1, x0 + 1, y + 3)
                paint(cv, ring, IRON, 2)
                px(cv, x0 - 2, y, IRON[4])
        cuff = rect(cv, x0 - 3, y1, x0 + 3, y1 + 3)
        paint(cv, cuff, IRON, 3)


def ivy_wall(cv):
    rnd = random.Random(93)
    for k in range(6):
        x = 12 + k * 7 + rnd.randrange(-1, 2)
        ln = rnd.randrange(14, 29)
        path = [(x + math.sin(t * 0.4 + k) * 1.5, 6 + t) for t in range(ln)]
        for (lx, ly) in path[::4]:
            bump(cv, lx + rnd.choice((-2, 2)), ly + 1, 3, 2.4, LEAF, sep=False)
        vline(cv, x, 6, 6 + ln, LEAF[1])
    paint(cv, rect(cv, 10, 6, 54, 9), LEAF, 2)
    tint(cv, rect(cv, 10, 6, 54, 7), LEAF[3])


# ------------------------------------------------------------------ peoples

def elf_lamp(cv):
    shadow(cv, 7)
    path = bezier([(32, 61), (31, 40), (34, 22), (30, 12)], 40)
    tube(cv, path, 3, 2, SILK.r, SILK.out)
    for side in (-1, 1):
        tube(cv, bezier([(31, 14), (31 + side * 6, 10), (31 + side * 4, 4)], 14), 1.6, 1, SILK.r, SILK.out)
    bump(cv, 31, 8, 4, 4, GLOW)
    tint(cv, ell(cv, 30, 7, 1.5, 1.5), GLOW[4])
    box(cv, 26, 38, 58, 2, 3, PALESTONE)


def elf_hanging(cv):
    paint(cv, rect(cv, 13, 5, 51, 8), SILK, 3)
    bump(cv, 13, 6, 2, 2, GOLD, sep=False)
    bump(cv, 51, 6, 2, 2, GOLD, sep=False)
    cloth = polym(cv, [(16, 8), (48, 8), (48, 50), (40, 54), (32, 50), (24, 54), (16, 50)])
    paint(cv, cloth, GREEN, 1)
    tint(cv, cloth & ~polym(cv, [(18, 10), (46, 10), (46, 48), (40, 51), (32, 47), (24, 51), (18, 48)]), GOLD[2])
    trunk = rect(cv, 31, 30, 34, 44)
    tint(cv, trunk, PALEWOOD[3])
    tint(cv, ell(cv, 32.5, 24, 10, 9), LEAF[3])
    tint(cv, ell(cv, 30, 22, 5, 4), LEAF[4])
    tint(cv, ell(cv, 41, 14, 3, 3) & ~ell(cv, 42.5, 13, 3, 3), CLOTH[4])


def elf_basin(cv):
    shadow(cv, 14)
    path = bezier([(32, 60), (30, 50), (34, 44), (32, 38)], 30)
    tube(cv, path, 6, 4, PALESTONE.r, PALESTONE.out)
    box(cv, 22, 42, 58, 2, 3, PALESTONE)
    cylinder(cv, CX, 32, 36, 17, 5, PALESTONE, open_top=True)
    tint(cv, ell(cv, CX, 32.5, 14, 3), GLOW[2])
    tint(cv, ell(cv, 27, 32, 5, 1.2), GLOW[4])
    for x, y in ((22, 26), (40, 24), (33, 21)):
        px(cv, x, y, GLOW[4])


def dwarf_keg(cv):
    shadow(cv, 20)
    for x in (16, 46):
        leg(cv, x, 50, 62, DARKWOOD, w=3)
    body = ell(cv, CX, 44, 20, 11)
    paint(cv, body, WOOD, 2)
    u = (cv.XX - CX) / 20
    tint(cv, body & (cv.YY < 39), WOOD[3])
    tint(cv, body & (cv.YY > 50), WOOD[1])
    for x in (20, 44):
        tint(cv, body & (np.abs(cv.XX - x) < 1.2), IRON[2])
    for y in (39, 44, 49):
        hline(cv, 14, 50, y, WOOD[1])
    _ = u
    face = ell(cv, 13, 44, 4, 10)
    paint(cv, face, WOOD, 3)
    paint(cv, rect(cv, 6, 45, 11, 48), COPPER, 3)
    paint(cv, rect(cv, 6, 48, 8, 52), COPPER, 2)


def dwarf_table(cv):
    shadow(cv, 21)
    for x in (13, 46):
        box(cv, x, x + 5, 41, 0, 21, STONE, lip=False)
    box(cv, 10, 54, 31, 8, 6, STONE, side=3)
    cylinder(cv, 22, 30, 36, 3, 1.4, COPPER)
    cylinder(cv, 40, 30, 36, 3, 1.4, COPPER)
    tint(cv, ell(cv, 22, 30, 2, 0.8), CLOTH[4])
    tint(cv, ell(cv, 40, 30, 2, 0.8), CLOTH[4])
    bump(cv, 31, 34, 4, 2, STRAW, sep=False)


def dwarf_trophy(cv):
    shadow(cv, 18)
    box(cv, 14, 50, 50, 4, 8, STONE, side=3)
    shield = ell(cv, CX, 32, 13, 13)
    paint(cv, shield, COPPER, 2)
    tint(cv, shield & ~ell(cv, CX, 32, 11, 11), GOLD[2])
    tint(cv, ell(cv, CX, 32, 4, 4), GOLD[3])
    for side in (-1, 1):
        tube(cv, [(CX + side * (12 - k * 0.6), 14 + k) for k in range(36)], 2, 2, WOOD.r, WOOD.out)
        blade = polym(cv, [(CX + side * 12, 12), (CX + side * 19, 9), (CX + side * 20, 20), (CX + side * 13, 18)])
        paint(cv, blade, IRON, 3)


def goblin_totem(cv):
    shadow(cv, 9)
    log_post(cv, CX, 20, 62, 6, DARKWOOD)
    for y in (36, 46):
        paint(cv, rect(cv, 28, y, 37, y + 3), RED, 2)
    skull = bump(cv, CX, 16, 7, 6, BONE)
    _ = skull
    paint(cv, rect(cv, 28, 19, 37, 24), BONE, 2)
    for x in (28, 34):
        tint(cv, rect(cv, x, 15, x + 3, 18), RED[1])
    for side in (-1, 1):
        tube(cv, bezier([(CX + side * 5, 12), (CX + side * 10, 10), (CX + side * 9, 2)], 14), 3, 1, BONE.r, BONE.out)
    for x in (25, 40):
        vline(cv, x, 26, 34, CLOTH[3])
        bump(cv, x, 35, 2, 2, GREEN, sep=False)


def goblin_scrap(cv):
    shadow(cv, 21)
    rnd = random.Random(87)
    pieces = [((20, 52), IRON, 8, 5), ((36, 54), WOOD, 9, 4), ((44, 47), IRON, 6, 5),
              ((26, 45), COPPER, 6, 4), ((34, 42), DARKWOOD, 7, 4), ((15, 57), STONE, 5, 3)]
    for (x, y), m, w, h in pieces:
        pts = [(x - w, y + h), (x - w + rnd.randrange(0, 3), y - h), (x + w - rnd.randrange(0, 3), y - h + rnd.randrange(0, 2)), (x + w, y + h)]
        mm = polym(cv, pts)
        paint(cv, mm, m, 2)
        tint(cv, mm & (cv.YY < y - h + 2), m[4])
        tint(cv, mm & (cv.XX > x + w - 2), m[1])
    cylinder(cv, 44, 36, 44, 4, 1.6, IRON)
    tube(cv, [(28 + k, 40 - k * 0.6) for k in range(14)], 2, 2, WOOD.r, WOOD.out)


def goblin_bed(cv):
    shadow(cv, 21)
    straw = polym(cv, [(10, 52), (14, 44), (50, 42), (54, 50), (50, 60), (14, 60)])
    paint(cv, straw, STRAW, 2)
    tint(cv, straw & (cv.YY < 48), STRAW[3])
    for x in range(14, 52, 5):
        hline(cv, x, x + 3, 56 + (x % 2), STRAW[1])
    pelt = polym(cv, [(22, 44), (46, 42), (48, 52), (24, 54)])
    paint(cv, pelt, FUR, 2)
    tint(cv, pelt & (cv.XX < 30), FUR[3])
    bump(cv, 16, 46, 5, 3, CLOTH)
    for x, y in ((30, 46), (38, 48)):
        hline(cv, x, x + 3, y, FUR[1])


# ------------------------------------------------------------------ rootlings

def _rootling(cv, eye):
    shadow(cv, 20)
    for side in (-1, 1):
        tube(cv, bezier([(CX + side * 12, 52), (CX + side * 18, 58), (CX + side * 22, 61)], 14), 5, 2, WOOD.r, WOOD.out)
    cylinder(cv, CX, 30, 58, 16, 5, WOOD, top_mat=PALEWOOD)
    for r in (3, 7, 11):
        tint(cv, ell(cv, CX, 30, r, r * 0.3) & ~ell(cv, CX, 30, r - 0.9, r * 0.3 - 0.5), PALEWOOD[1])
    for x in (21, 26, 38, 43):
        vline(cv, x, 36 + (x % 3), 57, WOOD[1])
    for x in (26, 38):
        m = ell(cv, x, 43, 2.4, 2.4)
        cv.rgba[m] = eye
        px(cv, x - 1, 42, (255, 255, 255, 255))


def root_cutter(cv):
    _rootling(cv, C("9aff6a"))
    tube(cv, [(36 + k * 0.5, 30 - k) for k in range(15)], 2, 2, WOOD.r, WOOD.out)
    blade = polym(cv, [(40, 14), (48, 11), (49, 20), (42, 20)])
    paint(cv, blade, IRON, 3)
    vline(cv, 48, 12, 20, IRON[4])


def root_delver(cv):
    _rootling(cv, C("ffb040"))
    tube(cv, [(26 + k * 0.6, 30 - k) for k in range(14)], 2, 2, WOOD.r, WOOD.out)
    tube(cv, bezier([(26, 16), (33, 14), (40, 18)], 12), 2.4, 1.4, IRON.r, IRON.out)
    bump(cv, 40, 28, 4, 3, COPPER)


def root_tender(cv):
    _rootling(cv, C("ff8ac8"))
    for x, m in ((25, PURPLE), (32, CLOTH), (39, GOLD)):
        vline(cv, x, 20, 30, LEAF[2])
        bump(cv, x, 18, 3, 3, m, sep=False)
        px(cv, x, 18, GOLD[4])
    can = rect(cv, 50, 48, 58, 58)
    paint(cv, can, BLUE, 2)
    tint(cv, rect(cv, 50, 48, 52, 58), BLUE[3])
    tube(cv, [(58 + k * 0.5, 50 - k) for k in range(5)], 1.6, 1.6, BLUE.r, BLUE.out)


def root_hollow(cv):
    shadow(cv, 21)
    for side in (-1, 1):
        tube(cv, bezier([(CX + side * 14, 52), (CX + side * 19, 58), (CX + side * 22, 61)], 14), 5, 2, WOOD.r, WOOD.out)
    cylinder(cv, CX, 32, 58, 18, 5, WOOD, top_mat=PALEWOOD)
    for r in (4, 9, 14):
        tint(cv, ell(cv, CX, 32, r, r * 0.28) & ~ell(cv, CX, 32, r - 0.9, r * 0.28 - 0.5), PALEWOOD[1])
    door = polym(cv, [(26, 59), (26, 47), (32, 42), (38, 47), (38, 59)])
    cv.rgba[door] = DARKWOOD[0]
    tint(cv, door & (cv.YY > 55), DARKWOOD[1])
    bump(cv, 44, 49, 1.6, 1.6, GOLD, sep=False)


# ------------------------------------------------------------------ big

def ballista(cv):
    shadow(cv, 26)
    for cx in (16, 48):
        w = ell(cv, cx, 54, 7, 7)
        paint(cv, w, DARKWOOD, 2)
        tint(cv, w & ~ell(cv, cx, 54, 5.6, 5.6), WOOD[3])
        tint(cv, ell(cv, cx, 54, 1.6, 1.6), IRON[3])
    box(cv, 12, 52, 44, 4, 6, WOOD)
    log_post(cv, CX, 30, 46, 6, WOOD)
    stock = polym(cv, [(14, 34), (50, 22), (52, 26), (16, 38)])
    paint(cv, stock, WOOD, 3)
    bow = bezier([(36, 6), (44, 22), (48, 42)], 30)
    tube(cv, bow, 3, 3, DARKWOOD.r, DARKWOOD.out)
    for k in range(36):
        px(cv, 36 + k * 0.1, 6 + k, CLOTH[4])
    tube(cv, [(18 + k, 34 - k * 0.33) for k in range(40)], 2, 2, PALEWOOD.r, PALEWOOD.out)
    paint(cv, polym(cv, [(56, 18), (62, 18), (58, 23)]), IRON, 3)


def iron_gate(cv):
    shadow(cv, 30)
    for x in (2, 54):
        box(cv, x, x + 8, 8, 4, 53, STONE, side=2)
        box(cv, x - 1, x + 9, 6, 2, 3, PALESTONE, sep=False)
    for x in range(12, 53, 4):
        vline(cv, x, 14, 61, IRON[2])
        vline(cv, x + 1, 14, 61, IRON[1])
        for y in range(14, 61):
            cv.out[y, x] = IRON.out
            cv.out[y, x + 1] = IRON.out
        paint(cv, polym(cv, [(x - 1, 14), (x + 0.5, 9), (x + 2, 14)]), IRON, 3)
    for y in (22, 46):
        paint(cv, rect(cv, 10, y, 54, y + 3), IRON, 3, sep=False)
        hline(cv, 10, 54, y, IRON[4])
    bump(cv, CX, 34, 3, 3, GOLD, sep=False)


def carriage(cv):
    shadow(cv, 28)
    body = box(cv, 8, 56, 14, 6, 34, BLUE, side=3)
    _ = body
    paint(cv, rect(cv, 6, 10, 58, 15), DARKWOOD, 3)
    hline(cv, 6, 58, 10, DARKWOOD[4])
    for x0 in (14, 40):
        tint(cv, rect(cv, x0, 24, x0 + 10, 36), CLOTH[1])
        tint(cv, rect(cv, x0 + 1, 25, x0 + 9, 30), GOLD[3])
        hline(cv, x0, x0 + 10, 24, GOLD[2])
    tint(cv, rect(cv, 28, 22, 36, 46), BLUE[1])
    px(cv, 34, 34, GOLD[4])
    hline(cv, 8, 56, 40, GOLD[2])
    for cx in (14, 50):
        w = ell(cv, cx, 52, 9, 9)
        paint(cv, w, DARKWOOD, 2)
        tint(cv, w & ~ell(cv, cx, 52, 7.4, 7.4), GOLD[2])
        for a in range(0, 360, 45):
            for r in range(1, 8):
                px(cv, cx + r * math.cos(math.radians(a)), 52 + r * math.sin(math.radians(a)), DARKWOOD[3])
        bump(cv, cx, 52, 2, 2, GOLD, sep=False)


PROPS.update({
    "brazier": brazier, "lantern": lantern, "candles": candles, "torch": torch, "wall_torch": wall_torch,
    "fireplace": fireplace, "standing_stone": standing_stone, "menhir": menhir, "obelisk": obelisk,
    "carved_pillar": carved_pillar, "rune_stele": rune_stele, "gravestone": gravestone, "stone_shard": stone_shard,
    "stone_pedestal": stone_pedestal, "chime_stone": chime_stone, "answer_tablet": answer_tablet,
    "fountain": fountain, "stone_planter": stone_planter, "rubble": rubble, "floor": floor, "soil": soil,
    "spike_trap": spike_trap, "bone_pile": bone_pile, "rug": rug, "pelt_rug": pelt_rug, "banner": banner,
    "stall": stall, "tent": tent, "cage": cage, "scarecrow": scarecrow, "cart": cart, "weapon_rack": weapon_rack,
    "trophy_stand": trophy_stand, "furnace": furnace, "cauldron": cauldron, "writing_desk": writing_desk,
    "herb_rack": herb_rack, "jar_shelf": jar_shelf, "loom": loom, "spinning_wheel": spinning_wheel,
    "tool_rack": tool_rack, "antler_mount": antler_mount, "cradle": cradle, "pots_rack": pots_rack,
    "yarn_basket": yarn_basket, "lever": lever, "hatch": hatch, "horn_post": horn_post, "waystone": waystone,
    "waystone_lit": waystone_lit, "cobweb": cobweb, "wall_carving": wall_carving, "chains": chains,
    "ivy_wall": ivy_wall, "elf_lamp": elf_lamp, "elf_hanging": elf_hanging, "elf_basin": elf_basin,
    "dwarf_keg": dwarf_keg, "dwarf_table": dwarf_table, "dwarf_trophy": dwarf_trophy,
    "goblin_totem": goblin_totem, "goblin_scrap": goblin_scrap, "goblin_bed": goblin_bed,
    "root_cutter": root_cutter, "root_delver": root_delver, "root_tender": root_tender, "root_hollow": root_hollow,
    "ballista": ballista, "iron_gate": iron_gate, "carriage": carriage,
})


# Run along a line from tile to tile: drawn edge to edge (10..53) and left
# open at both ends so neighbours join without a seam.
OPEN_ENDS = {"fence", "palisade", "ivy_wall"}
# Fill their tile and join their neighbours: no outline at all.
NO_OUTLINE = {"floor", "soil"}
# Allowed to be wider than a tile (fit_one_tile.BIG_DECOR).
BIG = {"stall", "tent", "carriage", "ballista", "iron_gate"}
TILE = 44


def squeeze(cv, width):
    """Narrows the drawing to `width` columns by dropping the columns most
    like their neighbour (plain stretches of board or stone), so nothing is
    resampled, then centres it on the tile."""
    solid = cv.rgba[..., 3] >= 200
    cols = np.nonzero(solid.any(axis=0))[0]
    if not len(cols):
        return
    x0, x1 = cols.min(), cols.max() + 1
    while x1 - x0 > width:
        a = cv.rgba[:, x0 + 1:x1 - 2].astype(int)
        b = cv.rgba[:, x0 + 2:x1 - 1].astype(int)
        cost = np.abs(a - b).sum(axis=(0, 2))
        # Prefer columns away from the middle details: a small bias to the sides.
        mid = np.abs(np.arange(len(cost)) - len(cost) / 2.0)
        x = x0 + 1 + int(np.argmin(cost * 4 - mid * 0.01))
        for arr in (cv.rgba, cv.out, cv.layer):
            arr[:, x:-1] = arr[:, x + 1:].copy()
        cv.rgba[:, -1] = 0
        x1 -= 1
    shift = int(round((CX - (x0 + x1) / 2.0)))
    if shift:
        for arr in (cv.rgba, cv.out, cv.layer):
            arr[:] = np.roll(arr, shift, axis=1)


def picture(name):
    cv = Canvas(64, 64, FOOT)
    PROPS[name](cv)
    if name in NO_OUTLINE:
        pass
    elif name in OPEN_ENDS_TOP:
        # Runs north-south reach the frame's top edge, so no outline closes them.
        cv.outline()
    elif name in OPEN_ENDS:
        cv.outline()
        cv.rgba[:, :10] = 0
        cv.rgba[:, 54:] = 0
    else:
        if name not in BIG:
            squeeze(cv, TILE - 2)
        cv.outline()
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv.image()


# ------------------------------------------------------------------ turned
# assets/sprites/decor_turned.png (tools/generate_turned.py): fence and
# palisade running north-south, their lone posts, benches and chairs
# seen from behind and from the side.

def fence_ns(cv):
    shadow(cv, 6, ry=2.0, alpha=45)
    # The two rails run away up the screen: seen end-on they stack into
    # one bar from the tile's top edge down to the post.
    for x0, top, bottom in ((30, 0, 52), (30, 0, 41)):
        m = rect(cv, x0, top, x0 + 5, bottom)
        paint(cv, m, WOOD, 2)
        vline(cv, x0, top, bottom, WOOD[4])
        vline(cv, x0 + 1, top, bottom, WOOD[3])
        vline(cv, x0 + 4, top, bottom, WOOD[1])
    for y in (12, 30):
        px(cv, 32, y, WOOD[1])
        px(cv, 32, y + 1, WOOD[1])
    log_post(cv, CX, 30, 62, 9, WOOD)


def fence_post(cv):
    shadow(cv, 7, ry=2.0, alpha=45)
    for y in (39, 50):
        m = rect(cv, 24, y, 41, y + 5)
        paint(cv, m, WOOD, 2)
        hline(cv, 24, 41, y, WOOD[4])
        hline(cv, 24, 41, y + 4, WOOD[1])
    log_post(cv, CX, 30, 62, 9, WOOD)


def palisade_ns(cv):
    shadow(cv, 7, ry=2.2, alpha=50)
    # Logs one behind another, running up the screen to the tile's edge.
    for k, top in enumerate((-22, -11, 0, 11, 22)):
        log_post(cv, CX + (1 if k % 2 else 0), top + (k % 2) * 2, 62 - (4 - k) * 11, 9, WOOD, point=True)
    paint(cv, rect(cv, 30, 0, 35, 48), DARKWOOD, 2, sep=False)
    tint(cv, rect(cv, 30, 0, 31, 48), DARKWOOD[4])
    log_post(cv, CX, 22, 62, 9, WOOD, point=True)


def palisade_post(cv):
    shadow(cv, 7, ry=2.2, alpha=50)
    log_post(cv, CX, 10, 62, 11, WOOD, point=True)
    paint(cv, rect(cv, 26, 44, 39, 48), DARKWOOD, 2)
    hline(cv, 26, 39, 44, DARKWOOD[4])


def bench_n(cv):
    bench(cv)


def bench_e(cv):
    shadow(cv, 9)
    # Side-on: the seat runs up the screen, legs at both ends.
    for y in (30, 56):
        leg(cv, 27, y - 8, y + 4 if y > 40 else y + 2, WOOD, w=3)
        leg(cv, 35, y - 8, y + 4 if y > 40 else y + 2, WOOD, w=3)
    m = rect(cv, 25, 18, 40, 50)
    paint(cv, m, WOOD, 3)
    vline(cv, 25, 18, 50, WOOD[4])
    vline(cv, 32, 19, 50, WOOD[2])
    vline(cv, 39, 18, 50, WOOD[1])
    box(cv, 25, 40, 50, 0, 4, WOOD, lip=False, sep=False)


def chair_n(cv):
    shadow(cv, 11)
    for x in (21, 41):
        leg(cv, x, 48, 61, WOOD, w=3)
    box(cv, 19, 45, 38, 5, 4, WOOD)
    # The backrest nearest: two posts and three slats over the seat.
    for x in (21, 42):
        post(cv, x + 1, 12, 61, 3, WOOD)
    for y in (16, 23, 30):
        paint(cv, rect(cv, 22, y, 42, y + 4), WOOD, 3)
        hline(cv, 22, 42, y, WOOD[4])
        hline(cv, 22, 42, y + 3, WOOD[1])


def chair_e(cv):
    shadow(cv, 9)
    for x in (26, 38):
        leg(cv, x, 47, 61, WOOD, w=3)
    box(cv, 25, 41, 40, 4, 5, WOOD)
    # The backrest at its west edge, seen side-on: one post and slat ends.
    post(cv, 26, 12, 61, 4, WOOD)
    for y in (16, 23, 30):
        paint(cv, rect(cv, 24, y, 28, y + 4), WOOD, 3, sep=False)
        hline(cv, 24, 28, y, WOOD[4])


TURNED = ["fence_ns", "fence_post", "palisade_ns", "palisade_post", "bench_n", "bench_e", "chair_n", "chair_e"]
PROPS.update({k: globals()[k] for k in TURNED})
OPEN_ENDS_TOP = {"fence_ns", "palisade_ns"}


# ------------------------------------------------------------------ chests
# assets/sprites/chests.png (tools/generate_chests.py): four grades, closed
# and open, frame grade * 2 + open.

GRADES = [
    # wood, bands, lock, lining
    (Mat("4a4640", "6a645a", "8a8274", "a8a090", "c4bcaa", out="2e2a26"), COPPER, IRON, RED),
    (DARKWOOD, IRON, IRON, RED),
    (RED, GOLD, GOLD, PURPLE),
    (Mat("16121e", "221c2e", "302840", "403656", "54486e", out="0e0a14"), PURPLE, GLOW, PURPLE),
]
COIN = GOLD


def _chest_body(cv, wood, band):
    box(cv, 12, 52, 36, 0, 24, wood, seams=2, lip=False)
    for x in (17, 45):
        tint(cv, rect(cv, x, 36, x + 3, 60), band[2])
        vline(cv, x, 36, 60, band[4])
    tint(cv, rect(cv, 12, 57, 52, 60), band[1])


def chest_frame(grade, open_lid):
    wood, band, lock, lining = GRADES[grade]
    cv = Canvas(64, 64, FOOT)
    shadow(cv, 21)
    if open_lid:
        # The lid thrown back: its lining facing us above the box.
        lid = rect(cv, 12, 12, 52, 34)
        paint(cv, lid, wood, 2)
        tint(cv, rect(cv, 15, 15, 49, 32), lining[2])
        tint(cv, rect(cv, 15, 15, 49, 18), lining[1])
        for x in (17, 45):
            tint(cv, rect(cv, x, 12, x + 3, 34), band[2])
        hline(cv, 12, 52, 12, wood[4])
        _chest_body(cv, wood, band)
        inside = rect(cv, 13, 34, 51, 38)
        cv.rgba[inside] = wood[0]
        for cx, cy, rx in ((22, 35, 8), (33, 33, 9), (43, 35, 8)):
            bump(cv, cx, cy, rx, 4, COIN, sep=False)
        for x, y, m in ((26, 32, RED), (38, 33, GLOW), (31, 30, GOLD)):
            paint(cv, rect(cv, x, y, x + 2, y + 2), m, 4, sep=False)
        for x, y in ((20, 33), (35, 31), (44, 34)):
            px(cv, x, y, COIN[4])
    else:
        _chest_body(cv, wood, band)
        # A rounded lid: its curved front, lit along the top.
        lid = rect(cv, 12, 24, 52, 36) | ell(cv, CX, 24, 20, 6)
        lid &= cv.YY >= 18
        paint(cv, lid, wood, 2)
        tint(cv, lid & (cv.YY < 24), wood[3])
        tint(cv, lid & (cv.YY < 21), wood[4])
        hline(cv, 12, 52, 30, wood[1])
        hline(cv, 12, 52, 35, wood[1])
        for x in (17, 45):
            tint(cv, lid & rect(cv, x, 0, x + 3, 64), band[2])
            tint(cv, lid & rect(cv, x, 0, x + 1, 64), band[4])
        paint(cv, rect(cv, 12, 35, 52, 37), band, 3)
        plate = polym(cv, [(28, 31), (37, 31), (37, 40), (32.5, 44), (28, 40)])
        paint(cv, plate, lock, 3)
        tint(cv, plate & (cv.XX > 35), lock[1])
        px(cv, 32, 35, lock[0])
        vline(cv, 32, 36, 39, lock[0])
        if grade == 1:
            for x in range(14, 52, 6):
                px(cv, x, 46, IRON[4])
                px(cv, x, 54, IRON[4])
        if grade == 2:
            paint(cv, rect(cv, 31, 34, 34, 37), RED, 4, sep=False)
    squeeze(cv, TILE - 2)
    cv.outline()
    if grade == 3:
        for x, y in ((12, 14), (50, 10), (40, 4) if open_lid else (44, 12), (20, 6)):
            px(cv, x, y, GLOW[4])
    return cv.image()


# ------------------------------------------------------------------ world props
# assets/sprites/props.png (Prop.Art): the small things of dungeons and camps.

def pillar(cv):
    shadow(cv, 15)
    box(cv, 16, 48, 53, 3, 7, STONE)
    cylinder(cv, CX, 12, 53, 10, 2.5, STONE)
    for x in (27, 32, 37):
        vline(cv, x, 14, 53, STONE[1])
    box(cv, 17, 47, 6, 3, 5, STONE)
    for x, y in ((22, 50), (24, 52), (41, 9)):
        bump(cv, x, y, 2.6, 1.8, GREEN, sep=False)
    vline(cv, 35, 20, 28, STONE[0])
    vline(cv, 36, 28, 33, STONE[0])


def wall(cv):
    shadow(cv, 21)
    box(cv, 10, 54, 28, 6, 26, STONE, side=3)
    for y in (40, 47):
        hline(cv, 11, 53, y, STONE[1])
    for k, y in enumerate((34, 41, 48)):
        for x in range(14 + (k % 2) * 6, 53, 12):
            vline(cv, x, y, y + 6, STONE[1])
    bump(cv, 46, 56, 3, 2, GREEN, sep=False)


def art_chest(cv):
    pass


def altar(cv):
    shadow(cv, 21)
    box(cv, 12, 52, 34, 6, 26, STONE, side=3)
    tint(cv, rect(cv, 16, 44, 48, 52), RED[2])
    tint(cv, rect(cv, 16, 44, 48, 45), RED[3])
    tint(cv, polym(cv, [(28, 52), (32, 57), (36, 52)]), RED[2])
    # A bowl for the flame on top, its lip at row 29.
    cup = polym(cv, [(26, 29), (38, 29), (36, 34), (28, 34)])
    paint(cv, cup, GOLD, 2)
    tint(cv, cup & (cv.XX < 31), GOLD[3])
    hline(cv, 26, 38, 29, GOLD[4])
    tint(cv, ell(cv, CX, 29, 5, 1), DARKSTONE[1])
    for x in (18, 46):
        paint(cv, rect(cv, x - 1, 30, x + 2, 35), WAX, 3)


def ladder(cv):
    for x in (18, 44):
        m = rect(cv, x, 1, x + 4, 63)
        paint(cv, m, WOOD, 2)
        vline(cv, x, 1, 63, WOOD[3])
        vline(cv, x + 3, 1, 63, WOOD[1])
    for y in range(6, 62, 8):
        paint(cv, rect(cv, 22, y, 44, y + 3), WOOD, 3, sep=False)
        hline(cv, 22, 44, y, WOOD[4])
        hline(cv, 22, 44, y + 2, WOOD[1])


def art_table(cv):
    # A work table with a hammer and a stone on it.
    shadow(cv, 20)
    for x in (13, 47):
        leg(cv, x, 36, 61, WOOD, w=4)
    paint(cv, rect(cv, 15, 50, 49, 52), WOOD, 1)
    box(cv, 10, 54, 26, 9, 6, WOOD)
    tube(cv, [(18 + k, 30) for k in range(14)], 2, 2, WOOD.r, WOOD.out)
    paint(cv, rect(cv, 30, 26, 35, 33), IRON, 2)
    bump(cv, 44, 30, 4, 3, STONE)


def bed(cv):
    shadow(cv, 21)
    box(cv, 10, 54, 19, 0, 10, WOOD, lip=False)
    for x in (10, 51):
        leg(cv, x, 50, 61, WOOD, w=3)
    m = rect(cv, 12, 28, 52, 52)
    paint(cv, m, CLOTH, 4)
    pillow = ell(cv, CX, 32, 14, 3.4)
    paint(cv, pillow, CLOTH, 3)
    tint(cv, ell(cv, 28, 31, 7, 1.4), CLOTH[4])
    blanket = rect(cv, 12, 38, 52, 52)
    paint(cv, blanket, RED, 2)
    hline(cv, 12, 52, 38, RED[4])
    hline(cv, 12, 52, 39, RED[3])
    tint(cv, rect(cv, 49, 40, 52, 52), RED[1])
    box(cv, 10, 54, 52, 0, 6, WOOD, lip=False)


def door(cv):
    shadow(cv, 21)
    box(cv, 11, 53, 5, 3, 56, STONE, side=3)
    d = polym(cv, [(17, 60), (17, 18), (22, 11), (42, 11), (47, 18), (47, 60)])
    paint(cv, d, WOOD, 2)
    for x in (23, 29, 35, 41):
        vline(cv, x, 12, 60, WOOD[1])
    tint(cv, d & (cv.XX < 19), WOOD[3])
    for y in (22, 48):
        tint(cv, rect(cv, 17, y, 47, y + 3), IRON[2])
        hline(cv, 17, 47, y, IRON[3])
    ring = ell(cv, 41, 36, 3, 3) & ~ell(cv, 41, 36, 1.6, 1.6)
    tint(cv, ring, GOLD[3])


def campfire(cv):
    # A ring of stones and crossed logs; the flame's base at (32, 50).
    for k in range(10):
        a = math.tau * k / 10
        x, y = CX + 17 * math.cos(a), 52 + 7 * math.sin(a)
        if y < 52:
            bump(cv, x, y, 3.6, 2.6, STONE)
    tint(cv, ell(cv, CX, 52, 14, 5), DARKSTONE[1])
    for a, b in (((20, 55), (42, 47)), ((44, 55), (22, 47)), ((26, 57), (40, 50))):
        tube(cv, [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, 20)], 4, 4, WOOD.r, WOOD.out)
    tint(cv, ell(cv, CX, 51, 5, 2), C("6a2410"))
    for k in range(10):
        a = math.tau * k / 10
        x, y = CX + 17 * math.cos(a), 52 + 7 * math.sin(a)
        if y >= 52:
            bump(cv, x, y, 3.6, 2.6, STONE)


def totem(cv):
    shadow(cv, 10)
    log_post(cv, CX, 26, 61, 6, DARKWOOD)
    cloth = polym(cv, [(24, 30), (40, 30), (38, 44), (35, 40), (32, 46), (29, 40), (26, 44)])
    paint(cv, cloth, RED, 2)
    tint(cv, cloth & (cv.XX < 28), RED[3])
    for side in (-1, 1):
        tube(cv, bezier([(CX + side * 7, 14), (CX + side * 15, 12), (CX + side * 17, 3)], 18), 4, 1.4, BONE.r, BONE.out)
    bump(cv, CX, 16, 9, 8, BONE)
    paint(cv, rect(cv, 26, 20, 39, 27), BONE, 2)
    for x in (26, 34):
        tint(cv, ell(cv, x + 2, 16, 2.4, 2.4), RED[1])
        px(cv, x + 2, 16, GOLD[4])
    for x in (29, 32, 35):
        vline(cv, x, 23, 26, BONE[0])


def art_chest_closed(cv):
    pass


ART = {"PILLAR": pillar, "WALL": wall, "ALTAR": altar, "LADDER": ladder, "TABLE": art_table, "BED": bed,
       "DOOR": door, "CAMPFIRE": campfire, "TOTEM": totem}
ART_INDEX = {"PILLAR": 0, "WALL": 1, "CHEST": 2, "CHEST_OPEN": 3, "ALTAR": 4, "LADDER": 7, "TABLE": 8, "BED": 9,
             "DOOR": 10, "CAMPFIRE": 11, "TOTEM": 12}


def art_picture(name):
    if name == "CHEST":
        return chest_frame(0 + 1, False)
    if name == "CHEST_OPEN":
        return chest_frame(1, True)
    cv = Canvas(64, 64, FOOT)
    ART[name](cv)
    if name != "LADDER":
        squeeze(cv, TILE - 2)
    cv.outline()
    return cv.image()


# ------------------------------------------------------------------ banners
# assets/sprites/banners.png (tools/generate_banners.py): 8 frames a row,
# the cloth stirring: each row of the cloth slides a little, more toward
# its free end, in a wave that runs down it.

BANNER_FRAMES = 8


def _wave(img, y0, y1, x0, x1, frame, amp):
    a = np.array(img)
    out = a.copy()
    out[y0:y1, x0:x1] = 0
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        dx = int(round(amp * t * math.sin(math.tau * frame / BANNER_FRAMES - y * 0.22)))
        for x in range(x0, x1):
            if a[y, x, 3] and x0 <= x + dx < x1:
                out[y, x + dx] = a[y, x]
    # Folds catch the light as they move.
    return Image.fromarray(out, "RGBA")


def banner_frames():
    rows = []
    for name, (y0, y1, x0, x1), amp in (("banner", (11, 46, 16, 50), 2.4), ("elf_hanging", (9, 56, 10, 54), 1.6)):
        base = picture(name)
        rows.append([_wave(base, y0, y1, x0, x1, f, amp) for f in range(BANNER_FRAMES)])
    return rows


def write_others():
    """Writes the turned, chest, banner sheets and the redrawn frames of
    props.png (the rest of props.png is generate_art's)."""
    root = os.path.join(HERE, "..", "assets", "sprites")
    sheet = Image.new("RGBA", (64 * len(TURNED), 64), (0, 0, 0, 0))
    for i, k in enumerate(TURNED):
        sheet.paste(picture(k), (i * 64, 0))
    sheet.save(os.path.join(root, "decor_turned.png"))
    sheet = Image.new("RGBA", (64 * 8, 64), (0, 0, 0, 0))
    for g in range(4):
        for o in (False, True):
            sheet.paste(chest_frame(g, o), ((g * 2 + int(o)) * 64, 0))
    sheet.save(os.path.join(root, "chests.png"))
    sheet = Image.new("RGBA", (64 * BANNER_FRAMES, 128), (0, 0, 0, 0))
    for r, row in enumerate(banner_frames()):
        for f, img in enumerate(row):
            sheet.paste(img, (f * 64, r * 64))
    sheet.save(os.path.join(root, "banners.png"))
    props = Image.open(os.path.join(root, "props.png")).convert("RGBA")
    paste_art(props)
    props.save(os.path.join(root, "props.png"))


def paste_art(props):
    for name, i in ART_INDEX.items():
        props.paste((0, 0, 0, 0), (i * 64, 0, i * 64 + 64, 64))
        props.paste(art_picture(name), (i * 64, 0))
    # The cave, portal and house frames are buildings (tools/buildings_own.py).
    import buildings_own
    for name, (i, fn) in buildings_own.SMALL_ART.items():
        props.paste((0, 0, 0, 0), (i * 64, 0, i * 64 + 64, 64))
        props.paste(buildings_own.small_picture(fn), (i * 64, 0))


def preview(out, names=None, zoom=3, old=None):
    names = names or list(PROPS)
    per = 10
    rows = (len(names) + per - 1) // per
    sheet = Image.new("RGBA", (per * 66, rows * 78), (76, 102, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        x, y = (i % per) * 66, (i // per) * 78
        sheet.alpha_composite(picture(n), (x, y + 12))
        d.text((x + 2, y), n[:11], fill=(255, 255, 255, 255))
        # A tile guide: 44 px wide.
        d.line((x + 10, y + 75, x + 53, y + 75), fill=(255, 220, 120, 255))
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(out)


# The chests, turned pieces, fences, benches, chairs, banners, the burning
# props and the props.png pieces are drawn by tools/props_own.py, which
# hands its drawings to this module when it loads.
import props_own  # noqa: E402,F401
# The rest of the decor sheet's pieces are redrawn in tools/decor_redraw.py.
import decor_redraw  # noqa: E402,F401


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        zoom = 3
        if "--zoom" in args:
            i = args.index("--zoom")
            zoom = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        preview(args[1], args[2:] or None, zoom)
