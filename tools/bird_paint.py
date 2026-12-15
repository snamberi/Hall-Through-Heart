#!/usr/bin/env python3
"""The birds (chicken, chick, pheasant), redrawn the way the beasts are
(tools/beast_paint.py): forms from real anatomy, lit as rounded volumes.

The species and poses still come from tools/generate_birds.py, so the
sheets keep their rows, cells and timing. What changed:

- the body, neck and head are one flowing outline: the full breast pushed
  forward, the back sloping to the rump, the soft belly, the neck rising in
  an S into the back of the head;
- the folded wing lies on the flank in three feather groups (coverts,
  secondaries, primaries), its trailing edge scalloped, the long primaries
  crossing over the rump; spread, the primaries fan out as separate fingers;
- the tail is drawn as feathers: the hen's arching sickles, the pheasant's
  long barred streamer, the chick's fluff;
- the legs have the bird's backward ankle under the feathered thigh, a
  scaled shank and splayed toes, curled when the foot is lifted;
- the head has a forehead, a hooked bill with a gape line, a ringed eye with
  a catch-light, the hen's serrated comb and hanging wattle.

Preview:  python3 tools/bird_paint.py --preview OUT.png
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from birds_own import materials, F, GROUND  # noqa: E402
from beast_paint import spline, smooth_mask, volume, paint  # noqa: E402
from trees_own import Canvas, separate  # noqa: E402
from decor_own import polym, ell, px  # noqa: E402
from animals_own import one, shifted, recolour, limb, close_edges, _mix  # noqa: E402


def body_outline(cv, spec, bx, by, rx, ry, hx, hy, r):
    """Breast, back, rump and belly with the neck rising into the head."""
    pts = [
        (bx - rx - 0.6, by - ry * 0.25),          # rump, under the tail
        (bx - rx * 0.55, by - ry * 0.85),         # lower back
        (bx + rx * 0.05, by - ry * 1.02),         # back
        (bx + rx * 0.45, by - ry * 0.95),         # shoulders
        (hx - r * 0.85, hy + r * 0.9),            # nape, the neck's back curve
        (hx - r * 0.6, hy),                       # back of the head
        (hx + r * 0.6, hy + r * 0.6),             # throat under the bill
        (hx + r * 0.2, hy + r * 1.4),             # front of the neck
        (bx + rx * 0.85, by - ry * 0.45),         # top of the breast
        (bx + rx + 0.7, by + ry * 0.05),          # breast, fullest
        (bx + rx * 0.6, by + ry * 0.75),          # lower breast
        (bx + rx * 0.05, by + ry + 0.4),          # belly
        (bx - rx * 0.6, by + ry * 0.7),           # vent
    ]
    m = smooth_mask(cv, pts)
    m |= ell(cv, hx + 0.5, hy + 0.5, r + 0.45, r + 0.35)
    return m


def head_of(spec, p, ry):
    hx0, hy0 = spec["head_at"]
    hx = hx0 + p["dx"] + p["head"][0]
    hy = hy0 + p["dy"] + p["head"][1] + ((GROUND - ry - spec["body_at"][1]) if p["sit"] else 0)
    return hx, hy


def legs(cv, spec, mats, bx, by, rx, ry, p):
    m = mats["legs"]
    body = mats["body"]
    thick = spec["leg_len"] >= 5
    for k, (lx, ly) in enumerate(p["legs"]):
        far = k == 0
        mat = shifted(m) if far else m
        x = bx - 1.5 + k * 3 + lx
        top = by + ry - 1.5
        foot = GROUND + ly
        if foot <= top + 1:
            continue
        # The feathered thigh, then the ankle (the joint that bends back),
        # then the scaled shank down to the toes.
        ankle = (x - (1.0 if thick else 0.4), top + (foot - top) * 0.35)
        w = 2.2 if thick else 1.4
        sm, st = limb(cv, [(x + 0.5, top), ankle, (x + 0.6 + lx * 0.15, foot - 1)], w, w * 0.8, mat, sep=not far)
        for y in range(int(ankle[1]) + 1, int(foot) - 1, 2):
            xs = np.nonzero(sm[y])[0]
            if len(xs):
                px(cv, xs[-1], y, mat.r[1])
        lifted = ly < 0
        fx, fy = x + 0.6 + lx * 0.15, foot - 1
        if lifted:
            # Toes curled under the lifted foot.
            line_pts = [(fx, fy), (fx + 1.5, fy + 1), (fx + 2.0, fy + 0.5)]
        else:
            line_pts = [(fx - 0.5, fy + 0.5), (fx + 2.5 + thick, fy + 0.5)]
        tm, _ = limb(cv, line_pts, 1.3, 1.1, mat, sep=False)
        px(cv, fx - 1.5, fy + (0 if lifted else 0.5), mat.r[1])  # the hind toe
        if not lifted:
            px(cv, fx + 3.5 + thick, fy + 0.5, _mix(mat.r[0], (40, 30, 20, 255), 0.4))  # claw
        if not far:
            # The fluff of the thigh over the top of the leg.
            fm = ell(cv, x + 0.2, top - 0.2, 2.2 if thick else 1.5, 1.8)
            paint(cv, fm, body, sep=False, lo=1, hi=2)


def tail(cv, spec, mats, bx, by, rx, ry, p):
    t = mats["tail"]
    lift = p["tail"]
    x0, y0 = bx - rx + 1, by - ry * 0.35
    kind = spec["tail_kind"]
    if kind == "hen":
        n = spec["tail_len"]
        # Sickle feathers arching up and back, the far ones darker; each is
        # its own tapered feather with a lit upper edge.
        # Drawn back to front: the tallest feather behind, each lower one
        # over it, so their edges show as a fan.
        for k in range(4):
            base = (x0 + 2.5 - k * 0.5, y0 + 1.5 + k * 0.5)
            mid = (x0 - 0.5 - k * 1.0, y0 - n * 0.85 - lift * 0.6 + k * 1.9)
            tip = (x0 - 3.0 - k * 1.5, y0 - n * 0.55 - lift + k * 2.6)
            limb(cv, [base, mid, tip], 3.6 - k * 0.3, 1.0, t, sep=True, bias=0.15 - k * 0.04)
    elif kind == "long":
        n = spec["tail_len"]
        a = (x0 + 2, y0 + 1)
        b = (x0 - n * 0.5, y0 - 1 - lift)
        c = (x0 - n, y0 - n * 0.24 - lift)
        tm, tt = limb(cv, [a, b, c], 3.8, 0.9, t, bias=0.1)
        along = (x0 + 2 - cv.XX)
        bars = tm & ((along.astype(int) % 4) == 0) & (along > 2)
        recolour(cv, bars, np.full(cv.XX.shape, 0), t)
        # A shorter feather alongside.
        limb(cv, [(x0 + 1, y0 + 2), (x0 - n * 0.35, y0 + 1 - lift * 0.5), (x0 - n * 0.6, y0 - n * 0.05 - lift * 0.6)], 2.6, 0.8, shifted(t), sep=True)
    else:
        m = smooth_mask(cv, [(x0 + 1.5, y0 - 0.5), (x0 - 2.5, y0 - 2.8 - lift), (x0 - 1.5, y0 + 0.5), (x0 + 1.5, y0 + 2.5)])
        paint(cv, m, t)


def wing(cv, spec, mats, bx, by, rx, ry, p):
    w = mats["wing"]
    state = p["wing"]
    if state == 0:
        sh = (bx + rx * 0.45, by - ry * 0.45)
        tip = (bx - rx - 2.0, by + ry * 0.05)
        pts = [sh, (bx + rx * 0.05, by - ry * 0.7), (bx - rx * 0.6, by - ry * 0.45), tip,
               (bx - rx * 0.55, by + ry * 0.42), (bx - rx * 0.05, by + ry * 0.62), (bx + rx * 0.4, by + ry * 0.3)]
        m = smooth_mask(cv, pts)
        separate(cv, m, w.out)
        t = volume(m, bias=0.05, lo=1, hi=4)
        # Three feather groups along the wing: coverts at the shoulder a tone
        # lighter, secondaries, then the primaries a tone deeper; a crisp
        # dark line where each group overlaps the next.
        u = (sh[0] - cv.XX) / max(1.0, sh[0] - tip[0])
        t = np.where(u < 0.32, np.minimum(t + 1, 4), t)
        t = np.where(u > 0.66, np.maximum(t - 1, 1), t)
        cv.shaded(m, t, w.r, w.out)
        for u0 in (0.32, 0.66):
            xb = sh[0] - u0 * (sh[0] - tip[0])
            edge = m & (np.abs(cv.XX - xb - (cv.YY - by) * 0.6) < 0.55) & (cv.YY > by - ry * 0.4)
            cv.rgba[edge] = w.r[0]
        # The scalloped trailing edge: a notch between each feather tip.
        ys_bot = np.where(m.any(axis=0), F - 1 - np.argmax(m[::-1], axis=0), -1)
        for x in range(int(tip[0]) + 2, int(sh[0]) - 1, 2):
            y = ys_bot[x]
            if y > 0:
                cv.rgba[y, x] = w.r[0]
                if m[y - 1, x]:
                    cv.rgba[y - 1, x] = w.r[1]
        return
    # Raised over the back and spread: the arm as one lit plane, the
    # primaries fanned as separate fingers.
    span = {1: 5, 2: 8, 3: 10}[state]
    sx, sy = bx + rx * 0.3, by - ry * 0.35
    wrist = (bx - span * 0.25, by - ry - span * 0.55)
    arm = smooth_mask(cv, [(sx + 1, sy + 1), (sx - 0.5, sy - 2.5), wrist, (wrist[0] - 1.5, wrist[1] + 2.5), (bx - rx * 0.55, by - ry * 0.05)])
    separate(cv, arm, w.out)
    t = volume(arm, bias=0.12, lo=2, hi=4)
    cv.shaded(arm, t, w.r, w.out)
    for k in range(4):
        a = math.radians(205 + k * 16 - state * 4)
        L = span * (0.55 + 0.1 * (3 - abs(k - 1)))
        base = (wrist[0] + 0.5 - k * 0.6, wrist[1] + 0.5 + k * 1.0)
        tip_ = (base[0] + math.cos(a) * L, base[1] + math.sin(a) * L * 0.9)
        limb(cv, [base, tip_], 2.4, 0.9, w, sep=True, bias=0.12 - k * 0.03)


def head(cv, spec, mats, hx, hy, r, p, body_mask):
    hm = ell(cv, hx + 0.5, hy + 0.5, r + 0.45, r + 0.35) | (body_mask & (cv.YY < hy + r * 0.9) & (cv.XX > hx - r))
    if spec["head"] != spec["feathers"]:
        hmask = ell(cv, hx + 0.5, hy + 0.5, r + 0.45, r + 0.35) | (body_mask & (cv.YY < hy + r + 0.5) & (cv.XX > hx - r - 1))
        ht = volume(hmask, bias=0.1, lo=1, hi=4)
        cv.shaded(hmask, ht, mats["head"].r, mats["head"].out)
        hm = hmask
    if spec["collar"]:
        ring_c = one(spec["collar"], spec["outline"], 0.82)
        mid_y = hy + r + 0.8
        recolour(cv, body_mask & (np.abs(cv.YY - mid_y) < 0.9) & (cv.XX > hx - r - 2), np.full(cv.XX.shape, 3), ring_c)
    if spec["comb"]:
        c = mats["comb"]
        # A serrated comb: four points along the crown.
        pts = [(hx - r * 0.9, hy - r + 1.0)]
        for k in range(4):
            x = hx - r * 0.8 + k * 1.5
            pts += [(x + 0.2, hy - r - 2.0 - (k in (1, 2)) * 0.8), (x + 0.9, hy - r - 0.4)]
        pts += [(hx + r * 0.5, hy - r + 1.2)]
        cm = polym(cv, pts) & ~(hm & (cv.YY > hy - r + 1))
        paint(cv, cm, c, sep=False, lo=1, hi=4)
    if spec["patch"]:
        pm = ell(cv, hx + 1.5, hy, 1.7, 1.5) & hm
        cv.rgba[pm] = spec["patch"]
    b = mats["beak"]
    bkx = hx + r + 1.0
    bl = 2.6 if r >= 4 else 2.0
    if p["peck"]:
        bm = polym(cv, [(bkx - 0.6, hy - 0.6), (bkx + 0.8, hy - 0.2), (bkx + bl * 0.7, hy + bl + 0.4), (bkx - 0.6, hy + 1.6)])
        gape = [(bkx, hy + 0.8)]
    else:
        bm = polym(cv, [(bkx - 0.6, hy - 1.0), (bkx + 0.6, hy - 0.8), (bkx + bl, hy + 0.4), (bkx + bl - 0.4, hy + 1.2), (bkx - 0.6, hy + 1.6)])
        gape = [(bkx, hy + 0.6), (bkx + 1, hy + 0.6)]
    separate(cv, bm, b.out)
    bt = np.where(cv.YY < hy + 0.5, 3, 1)
    cv.shaded(bm, bt, b.r, b.out)
    for (x, y) in gape:
        if bm[int(y), int(x)]:
            cv.rgba[int(y), int(x)] = b.r[0]
    if spec["wattle"]:
        c = mats["comb"]
        wm = smooth_mask(cv, [(bkx - 1.0, hy + 1.6), (bkx + 0.8, hy + 1.8), (bkx + 0.6, hy + 4.4), (bkx - 0.6, hy + 4.6)])
        paint(cv, wm, c, sep=True, lo=1, hi=3)
    ex, ey = int(hx + r * 0.3), int(hy - 1)
    if p["eye_shut"]:
        px(cv, ex - 1, ey + 1, mats["head"].r[0])
        px(cv, ex, ey + 1, mats["head"].r[0])
    else:
        if spec["eye"][0] > 200:
            # A pale iris round a dark pupil.
            px(cv, ex, ey, spec["eye"])
            px(cv, ex + 1, ey, (26, 20, 20, 255))
        else:
            px(cv, ex, ey, spec["eye"])
            px(cv, ex, ey + 1, spec["eye"])
        if r >= 4:
            # A ring of bare skin round the eye, a tone deeper.
            px(cv, ex - 1, ey, mats["head"].r[1])
            px(cv, ex - 1, ey + 1, mats["head"].r[1])
    return hm


def draw(spec, p):
    cv = Canvas(F, F, GROUND + 1)
    mats = materials(spec)
    bx, by = spec["body_at"]
    bx += p["dx"]
    by += p["dy"]
    rx, ry = spec["body"]
    r = spec["head_r"]
    if p["lying"]:
        return lying(cv, spec, mats, bx, rx, ry, p)
    if p["sit"]:
        by = GROUND - ry + p["dy"]
    hx, hy = head_of(spec, p, ry)
    cv.foot = GROUND
    cv.shadow(bx + 1, rx + 2, ry=2.2, alpha=72, contact=True)
    cv.foot = GROUND + 1
    tail(cv, spec, mats, bx, by, rx, ry, p)
    if not p["sit"]:
        legs(cv, spec, mats, bx, by, rx, ry, p)
    body = body_outline(cv, spec, bx, by, rx, ry, hx, hy, r)
    if p["sit"]:
        body &= cv.YY <= GROUND
    separate(cv, body, mats["body"].out)
    bt = volume(body, bias=0.06, lo=1, hi=4, squash=1.1)
    cv.shaded(body, bt, mats["body"].r, mats["body"].out)
    if "breast" in mats:
        br = body & (cv.XX > bx + rx * 0.2) & (cv.YY > by - ry * 0.55)
        recolour(cv, br, np.clip(bt, 1, 3), mats["breast"])
        # The pheasant's dark crescent spots, in rows down the flank.
        for k in range(10):
            x, y = int(bx - rx * 0.4 + k * 1.9), int(by - ry * 0.2 + (k % 3) * 2)
            if body[y, x] and body[y, x + 1]:
                cv.rgba[y, x] = mats["body"].r[0]
                cv.rgba[y, x + 1] = mats["body"].r[1]
    else:
        # Breast feathers: short staggered scallops in the light-to-shade
        # turn only, never in full light or deep shade.
        for y in range(int(by - ry * 0.1), int(by + ry - 1), 3):
            for x in range(int(bx + rx * 0.15), int(bx + rx + 1)):
                if body[y, x] and body[y + 1, x] and bt[y, x] in (2, 3) and (x + y // 3) % 3 == 0:
                    cv.rgba[y, x] = mats["body"].r[max(0, int(bt[y, x]) - 1)]
    wing(cv, spec, mats, bx, by, rx, ry, p)
    head(cv, spec, mats, hx, hy, r, p, body)
    if p["feather"]:
        fx, fy = p["feather"]
        fm = smooth_mask(cv, [(fx - 0.5, fy + 0.5), (fx + 2.5, fy - 0.8), (fx + 3.2, fy + 0.8), (fx + 0.2, fy + 2.0)])
        paint(cv, fm, mats["body"], sep=False, lo=2)
    cv.outline()
    close_edges(cv)
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    return cv.image()


def lying(cv, spec, mats, bx, rx, ry, p):
    """On its side: the body flat on the ground, the legs stiff in the
    air, the head lolled forward."""
    by = GROUND - ry + 1
    r = spec["head_r"]
    cv.foot = GROUND
    cv.shadow(bx + 1, rx + 3, ry=2.2, alpha=72, contact=True)
    cv.foot = GROUND + 1
    t = mats["tail"]
    n = min(spec["tail_len"], 12)
    limb(cv, [(bx - rx + 2, by + 1), (bx - rx - n * 0.6, by + 2), (bx - rx - n, by + 3.5)], 3.2, 1.0, t)
    lm = mats["legs"]
    for k, lx in enumerate((-2, 1)):
        x = bx + lx
        limb(cv, [(x, by - ry + 2), (x + 1.5, by - ry - 1.5 + k), (x + 2.5, by - ry - 3 + k)], 1.6, 1.2, lm, sep=False)
        px(cv, x + 3.5, by - ry - 3 + k, lm.r[1])
        px(cv, x + 2.5, by - ry - 4 + k, lm.r[1])
    hx, hy = bx + rx + 2, by + 2
    body = smooth_mask(cv, [(bx - rx - 0.5, by), (bx - rx * 0.4, by - ry + 0.6), (bx + rx * 0.5, by - ry + 0.4),
                            (bx + rx + 0.5, by - 0.5), (hx - 0.5, hy - r + 0.5), (hx + r + 0.4, hy),
                            (hx + r * 0.4, hy + r - 0.4), (bx + rx * 0.4, by + ry - 0.6), (bx - rx * 0.5, by + ry - 0.8)])
    body &= cv.YY <= GROUND
    separate(cv, body, mats["body"].out)
    bt = volume(body, bias=0.04, lo=1, hi=4)
    cv.shaded(body, bt, mats["body"].r, mats["body"].out)
    if spec["head"] != spec["feathers"]:
        hm = body & ell(cv, hx + 0.5, hy + 0.5, r + 0.8, r + 0.6)
        recolour(cv, hm, bt, mats["head"])
    # The limp wing over the flank.
    wm = smooth_mask(cv, [(bx + rx * 0.4, by - ry * 0.4), (bx - rx * 0.8, by - ry * 0.2), (bx - rx - 1, by + 1), (bx - rx * 0.2, by + ry * 0.4)]) & body
    recolour(cv, wm, np.clip(bt - 1, 1, 3), mats["wing"])
    if spec["comb"]:
        cm = smooth_mask(cv, [(hx - 1.5, hy - r + 0.8), (hx - 0.5, hy - r - 1.4), (hx + 1.0, hy - r - 0.6), (hx + 2.0, hy - r - 1.6), (hx + 2.5, hy - r + 1.0)])
        paint(cv, cm, mats["comb"], sep=True)
    b = mats["beak"]
    bm = smooth_mask(cv, [(hx + r - 0.5, hy - 0.2), (hx + r + 2.6, hy + 1.0), (hx + r - 0.5, hy + 2.0)])
    separate(cv, bm, b.out)
    cv.shaded(bm, np.where(cv.YY < hy + 1, 3, 1), b.r, b.out)
    # The eye: a little cross.
    for dx, dy in ((0, -1), (1, 0), (2, -1), (2, 1), (0, 1)):
        px(cv, hx + dx, hy + dy - 0.5, mats["head"].r[0])
    if p["feather"]:
        fx, fy = p["feather"]
        fm = smooth_mask(cv, [(fx - 0.5, fy + 0.5), (fx + 2.5, fy - 0.8), (fx + 3.2, fy + 0.8), (fx + 0.2, fy + 2.0)])
        paint(cv, fm, mats["body"], sep=False, lo=2)
    cv.outline()
    close_edges(cv)
    return cv.image()


def preview(out, zoom=4):
    from PIL import Image
    import generate_birds as GB
    import birds_own
    rows = [("idle", 0), ("idle", 2), ("walk", 2), ("lunge", 1), ("stretch", 2), ("rest", 0), ("death", 6)]
    names = list(GB.SPECIES)
    o = Image.new("RGBA", (len(rows) * 64, len(names) * 2 * 50), (84, 110, 64, 255))
    for i, n in enumerate(names):
        for k, fn in enumerate((birds_own.draw, draw)):
            for c, (row, f) in enumerate(rows):
                img = fn(GB.SPECIES[n], GB.ANIMS[row][f]).crop((16, 30, 80, 80))
                o.alpha_composite(img, (c * 64, (i * 2 + k) * 50))
    o.resize((o.width * zoom, o.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        preview(args[1], int(args[2]) if len(args) > 2 else 4)
