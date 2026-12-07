#!/usr/bin/env python3
"""The birds (chicken, chick, pheasant), painted in our own code in the
reference pack's look, like the beasts (tools/animals_own.py): every part
edged 1 px in a dark tone of its own colour, never black; forms lit from the
upper left in five hue-shifted tones; feathers laid in clean rows.

The species and poses come from tools/generate_birds.py (so the sheets keep
their rows and timing); this module only paints them.

Preview:  python3 tools/birds_own.py --preview OUT.png [--zoom N]
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trees_own import Canvas, separate, lit_tone  # noqa: E402
from decor_own import rect, polym, ell, px  # noqa: E402
from animals_own import ramp, one, shifted, recolour, limb, shape, close_edges, _mix  # noqa: E402

F = 96
GROUND = 73


def materials(spec):
    out = spec["outline"]
    f = spec["feathers"]
    m = {
        "body": ramp(f[0], f[1], f[2], out),
        "wing": ramp(spec["wing"][0], spec["wing"][1], spec["wing"][2], out),
        "tail": ramp(spec["tail"][0], spec["tail"][1], spec["tail"][2], out),
        "head": ramp(spec["head"][0], spec["head"][1], spec["head"][2], _mix(spec["head"][3], out, 0.5)),
        "beak": ramp(_mix(spec["beak"][0], (255, 255, 255, 255), 0.25), spec["beak"][0], spec["beak"][1]),
        "legs": ramp(_mix(spec["legs"][0], (255, 255, 255, 255), 0.2), spec["legs"][0], spec["legs"][1]),
    }
    if spec["comb"]:
        m["comb"] = ramp(_mix(spec["comb"][0], (255, 220, 200, 255), 0.3), spec["comb"][0], spec["comb"][1])
    if spec["breast"]:
        m["breast"] = one(spec["breast"][0], out, 0.78)
    return m


def egg(cv, bx, by, rx, ry):
    """The body: an egg, the breast full and forward, the back sloping to
    the tail."""
    m = ell(cv, bx + 0.5, by + 0.5, rx + 0.4, ry + 0.4)
    m |= ell(cv, bx + rx * 0.3 + 0.5, by + ry * 0.18 + 0.5, rx * 0.75, ry * 0.95)
    m |= ell(cv, bx - rx * 0.55 + 0.5, by - ry * 0.15 + 0.5, rx * 0.5, ry * 0.7)
    return m


def body_tone(cv, m, bx, by, rx, ry):
    t = np.clip(lit_tone(cv, bx - 1, by - 1, rx + 1.5, ry + 1.5, 0.05), 1, 3)
    top = m & ~np.roll(m, 1, axis=0)
    t = np.where(top & (cv.XX > bx - rx * 0.7), 4, t)
    under = m & ~np.roll(m, -1, axis=0)
    return np.where(under, 1, t)


def feather_rows(cv, mask, tone, mat, y0, y1, step=2, offset=0):
    """Rows of feather tips: short scallops a tone darker, staggered."""
    for r, y in enumerate(range(int(y0), int(y1), step)):
        for x in range(0, F):
            if not mask[y, x] or (x + r + offset) % 3 == 0:
                continue
            if mask[y - 1, x] and mask[y + 1, x] if 0 < y < F - 1 else False:
                cv.rgba[y, x] = mat.r[max(0, int(tone[y, x]) - 1)]


# ------------------------------------------------------------------ parts
def legs(cv, spec, mats, bx, by, ry, p):
    m = mats["legs"]
    thick = spec["leg_len"] >= 5
    for k, (lx, ly) in enumerate(p["legs"]):
        far = k == 0
        mat = shifted(m) if far else m
        x = bx - 2 + k * 3 + lx
        top = by + ry - 2
        foot = GROUND + ly
        if foot <= top:
            continue
        shank = rect(cv, x, top, x + (2 if thick else 1), foot)
        cv.fill(shank, mat.r[2], mat.out)
        if thick:
            cv.rgba[shank & (cv.XX > x + 1)] = mat.r[1]
        # Scales: a darker pixel every third row.
        for y in range(int(top) + 1, int(foot), 3):
            px(cv, x, y, mat.r[1])
        # Three toes forward, one back.
        toes = rect(cv, x - 1, foot - 1, x + (4 if thick else 3), foot)
        cv.fill(toes & (cv.rgba[..., 3] < 200), mat.r[2], mat.out)
        px(cv, x - 1, foot - 1, mat.r[1])


def tail(cv, spec, mats, bx, by, rx, ry, p):
    t = mats["tail"]
    lift = p["tail"]
    x0, y0 = bx - rx + 1, by - 1
    kind = spec["tail_kind"]
    if kind == "hen":
        # An upright fan of tail feathers arching back from the rump.
        n = spec["tail_len"]
        for k in range(3):
            base = (x0 + 2 - k, y0 + 1)
            tip = (x0 - 3 - k * 1.5, y0 - n + 1 + k * 2 - lift)
            mid = (x0 - 3 - k, y0 - n * 0.5 - lift * 0.5)
            limb(cv, [base, mid, tip], 3.6 - k * 0.4, 2.0, t if k else shifted(t), sep=(k == 0), bias=0.1)
    elif kind == "long":
        # A long barred tail streaming back and a little up.
        n = spec["tail_len"]
        tm, tt = limb(cv, [(x0 + 2, y0 + 1), (x0 - n * 0.5, y0 - 1 - lift), (x0 - n, y0 - n * 0.22 - lift)], 3.6, 1.4, t, bias=0.1)
        along = (x0 + 2 - cv.XX)
        bars = tm & ((along.astype(int) % 4) == 0)
        recolour(cv, bars, np.full(cv.XX.shape, 1), t)
    else:
        m = polym(cv, [(x0 + 1, y0 - 0.5), (x0 - 2.5, y0 - 2.5 - lift), (x0 + 1, y0 + 2)])
        shape(cv, m, t, x0, y0 - 1, 2, 2)


def wing(cv, spec, mats, bx, by, rx, ry, p, body):
    w = mats["wing"]
    state = p["wing"]
    if state == 0:
        # Folded on the flank: coverts over the shoulder, the long flight
        # feathers laid back toward the tail.
        m = ell(cv, bx - 0.5, by + 1, rx * 0.72, ry * 0.6)
        m |= polym(cv, [(bx - rx * 0.2, by - ry * 0.15), (bx - rx - 1.5, by + ry * 0.2), (bx - rx * 0.3, by + ry * 0.6)])
        separate(cv, m, w.out)
        t = np.clip(lit_tone(cv, bx - 1, by - 1, rx * 0.8, ry * 0.7, 0.1), 1, 3)
        t = np.where(m & ~np.roll(m, 1, axis=0), 4, t)
        cv.shaded(m, t, w.r, w.out)
        ys = np.nonzero(m.any(axis=1))[0]
        if len(ys) >= 4:
            feather_rows(cv, m, t, w, ys.min() + 2, ys.max(), step=2)
        return
    # Raised over the back, spread wider each step: primaries fanned.
    span = {1: 5, 2: 8, 3: 10}[state]
    sx, sy = bx + rx * 0.25, by - ry * 0.35
    tip = (bx - span * 0.7, by - ry - span * 0.7)
    m = polym(cv, [(sx + 1, sy + 1), (sx - 1, sy - 3), tip, (tip[0] - 2, tip[1] + 3), (bx - rx * 0.55, by - ry * 0.1)])
    separate(cv, m, w.out)
    t = np.clip(lit_tone(cv, sx - 2, sy - 3, span * 0.7 + 2, span * 0.6 + 2, 0.15), 1, 4)
    cv.shaded(m, t, w.r, w.out)
    for k in range(1, 4):
        a = (sx - 1 + (tip[0] - 2 - sx) * k / 4, sy + (tip[1] + 3 - sy) * k / 4)
        for s in np.linspace(0, 1, 8):
            xx, yy = int(a[0] + (tip[0] - a[0]) * s * 0.7), int(a[1] + (tip[1] - a[1]) * s * 0.7 + 1)
            if 0 <= xx < F and 0 <= yy < F and m[yy, xx]:
                cv.rgba[yy, xx] = w.r[1]


def head(cv, spec, mats, bx, by, rx, ry, p):
    hx0, hy0 = spec["head_at"]
    hx = hx0 + p["dx"] + p["head"][0]
    hy = hy0 + p["dy"] + p["head"][1] + ((GROUND - ry - spec["body_at"][1]) if p["sit"] else 0)
    r = spec["head_r"]
    body_mat, head_mat = mats["body"], mats["head"]
    # The neck rises from the breast to the head, merging into both.
    nm, nt = limb(cv, [(bx + rx * 0.45, by - ry * 0.3), ((bx + rx * 0.45 + hx) / 2 + 0.5, (by - ry * 0.3 + hy) / 2), (hx - 0.5, hy + 0.5)],
                  r * 1.7, r * 1.4, body_mat if spec["collar"] is None else head_mat, sep=False, bias=0.1)
    if spec["collar"]:
        ring_c = one(spec["collar"], spec["outline"], 0.82)
        mid_y = hy + r + 0.5
        recolour(cv, nm & (np.abs(cv.YY - mid_y) < 1.0), np.full(cv.XX.shape, 3), ring_c)
        recolour(cv, nm & (cv.YY > mid_y + 0.9), nt, body_mat)
    hm = ell(cv, hx + 0.5, hy + 0.5, r + 0.4, r + 0.3)
    shape(cv, hm, head_mat, hx - 0.5, hy - 0.5, r + 1, r + 1, bias=0.1, sep=False)
    if spec["comb"]:
        c = mats["comb"]
        cm = np.zeros(cv.XX.shape, bool)
        for k in range(3):
            cm |= ell(cv, hx - 1.2 + k * 1.6 + 0.5, hy - r - 0.3 - (k == 1) * 0.6, 1.3, 1.5)
        cm &= ~hm | (cv.YY < hy - r + 1)
        shape(cv, cm, c, hx, hy - r - 1, 3, 2, bias=0.2)
    if spec["patch"]:
        pm = ell(cv, hx + 1.5, hy, 1.6, 1.4) & hm
        cv.rgba[pm] = spec["patch"]
    # Beak, pointing down when it pecks: upper bill lit, lower in shade.
    b = mats["beak"]
    bkx = hx + r
    if p["peck"]:
        bm = polym(cv, [(bkx - 0.8, hy - 0.4), (bkx + 1.9, hy + 2.8), (bkx - 1.2, hy + 1.6)])
    else:
        bm = polym(cv, [(bkx - 0.6, hy - 1.0), (bkx + 2.8, hy + 0.6), (bkx - 0.6, hy + 1.6)])
    cv.shaded(bm, np.where(cv.YY < hy + 0.6, 3, 1), b.r, b.out)
    if spec["wattle"]:
        c = mats["comb"]
        wm = ell(cv, bkx - 0.2, hy + 2.6, 1.0, 1.6)
        shape(cv, wm, c, bkx - 0.5, hy + 2, 1.2, 1.6)
    ex, ey = hx + 1, hy - 1
    if p["eye_shut"]:
        px(cv, ex - 1, ey + 1, head_mat.r[0])
        px(cv, ex, ey + 1, head_mat.r[0])
    else:
        px(cv, ex, ey, spec["eye"])
        if spec["eye"][0] > 200:
            px(cv, ex, ey + 1, (26, 20, 20, 255))
        elif r >= 4:
            px(cv, ex, ey + 1, _mix(spec["eye"], (0, 0, 0, 255), 0.3))
    return hm


def draw(spec, p):
    cv = Canvas(F, F, GROUND + 1)
    mats = materials(spec)
    bx, by = spec["body_at"]
    bx += p["dx"]
    by += p["dy"]
    rx, ry = spec["body"]
    if p["lying"]:
        return lying(cv, spec, mats, bx, rx, ry, p)
    if p["sit"]:
        # Sitting puffed up: the body settles right onto the ground.
        by = GROUND - ry + p["dy"]
    cv.foot = GROUND
    cv.shadow(bx, rx + 2, ry=2.0, alpha=62, contact=False)
    cv.foot = GROUND + 1
    if not p["sit"]:
        legs(cv, spec, mats, bx, by, ry, p)
    tail(cv, spec, mats, bx, by, rx, ry, p)
    body = egg(cv, bx, by, rx, ry)
    separate(cv, body, mats["body"].out)
    bt = body_tone(cv, body, bx, by, rx, ry)
    cv.shaded(body, bt, mats["body"].r, mats["body"].out)
    if "breast" in mats:
        br = body & (cv.XX > bx + rx * 0.25) & (cv.YY > by - ry * 0.4)
        recolour(cv, br, np.clip(bt, 1, 3), mats["breast"])
        # The pheasant's dark scalloped spots down its flank.
        for k in range(7):
            x, y = bx - rx + 3 + k * 2, by - 1 + (k % 3)
            if body[y, x]:
                cv.rgba[y, x] = mats["body"].r[0]
    else:
        feather_rows(cv, body & (cv.XX > bx + rx * 0.2), bt, mats["body"], by - ry * 0.2, by + ry - 1, step=3, offset=1)
    wing(cv, spec, mats, bx, by, rx, ry, p, body)
    head(cv, spec, mats, bx, by, rx, ry, p)
    if p["feather"]:
        fx, fy = p["feather"]
        fm = polym(cv, [(fx - 0.5, fy + 0.5), (fx + 2.5, fy - 0.5), (fx + 3, fy + 1), (fx, fy + 2)])
        shape(cv, fm, mats["body"], fx + 1, fy, 2, 1.5, sep=False)
    cv.outline()
    close_edges(cv)
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv.image()


def lying(cv, spec, mats, bx, rx, ry, p):
    """On its side: the body flat on the ground, the legs stiff in the
    air, the head lolled forward."""
    by = GROUND - ry + 1
    cv.foot = GROUND
    cv.shadow(bx, rx + 3, ry=2.0, alpha=62, contact=False)
    cv.foot = GROUND + 1
    t = mats["tail"]
    n = min(spec["tail_len"], 12)
    limb(cv, [(bx - rx + 2, by + 1), (bx - rx - n * 0.6, by + 2), (bx - rx - n, by + 3)], 3.0, 1.6, t)
    lm = mats["legs"]
    for k, lx in enumerate((-2, 1)):
        x = bx + lx
        limb(cv, [(x, by - ry + 2), (x + 2, by - ry - 3 + k)], 1.6, 1.4, lm, sep=False)
        px(cv, x + 3, by - ry - 3 + k, lm.r[1])
    body = ell(cv, bx + 0.5, by + 0.5, rx + 0.4, ry - 0.6)
    separate(cv, body, mats["body"].out)
    cv.shaded(body, body_tone(cv, body, bx, by, rx, ry - 1), mats["body"].r, mats["body"].out)
    r = spec["head_r"]
    hx, hy = bx + rx + 2, by + 2
    hm = ell(cv, hx + 0.5, hy + 0.5, r + 0.3, r - 0.5)
    shape(cv, hm, mats["head"], hx, hy - 1, r + 1, r, sep=True)
    if spec["comb"]:
        cm = ell(cv, hx + 0.5, hy - r + 1, 1.6, 1.2)
        shape(cv, cm, mats["comb"], hx, hy - r, 2, 1.5)
    b = mats["beak"]
    bm = polym(cv, [(hx + r - 0.5, hy), (hx + r + 2.5, hy + 1.2), (hx + r - 0.5, hy + 2)])
    cv.shaded(bm, np.full(cv.XX.shape, 2), b.r, b.out)
    # The eye: a little cross.
    for dx, dy in ((0, -1), (1, 0), (2, -1)):
        px(cv, hx + dx, hy + dy, mats["head"].r[0])
    if p["feather"]:
        fx, fy = p["feather"]
        fm = polym(cv, [(fx - 0.5, fy + 0.5), (fx + 2.5, fy - 0.5), (fx + 3, fy + 1), (fx, fy + 2)])
        shape(cv, fm, mats["body"], fx + 1, fy, 2, 1.5, sep=False)
    cv.outline()
    close_edges(cv)
    return cv.image()


# ------------------------------------------------------------------ preview
def preview(out, zoom=4):
    import generate_birds as GB
    names = list(GB.SPECIES)
    rows = ["idle", "walk", "lunge", "death", "rest", "stretch"]
    sheet = Image.new("RGBA", (len(rows) * 64, len(names) * 50 + 10), (76, 102, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        for k, row in enumerate(rows):
            fr = GB.ANIMS[row][min(len(GB.ANIMS[row]) - 1, 1 if row != "death" else 6)]
            img = draw(GB.SPECIES[n], fr).crop((16, 30, 80, 80))
            sheet.alpha_composite(img, (k * 64, i * 50 + 10))
        d.text((2, i * 50), n, fill="white")
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        zoom = 4
        if "--zoom" in args:
            i = args.index("--zoom")
            zoom = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        preview(args[1], zoom)
