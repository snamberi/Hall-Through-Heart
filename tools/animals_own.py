#!/usr/bin/env python3
"""The four-legged animals, painted in our own code in the reference pack's
look (hth-dimraeth-reference): every part edged 1 px in a dark tone of its
own material (coat, hoof, horn, mane), never black; forms lit from the
upper left in five tones with a warm highlight and a cool deep shade; the
far legs a tone darker than the near ones so the body reads in depth;
markings laid in clean shapes, never per-pixel noise.

The species (colours, proportions, ears, horns, tails, markings) and the
poses that make every frame come from tools/generate_beasts.py, so the
sheets keep their rows, timing and sizes; this module only paints them.

Preview:  python3 tools/animals_own.py --preview OUT.png [names] [--zoom N]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trees_own import Canvas, darker, separate, lit_tone, tube, bezier, rim_light  # noqa: E402
from decor_own import Mat, rect, polym, ell, tint, px  # noqa: E402

F = 96
GROUND = 73


# ------------------------------------------------------------------ colours
def _mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3)) + (255,)


def ramp(light, mid, dark, out=None):
    """Five tones from three, hue-shifted: the highlight warmer, the deep
    tone cooler; the outline a dark tone of the same colour."""
    hi = _mix(light, (255, 246, 214), 0.32)
    deep = _mix(darker(dark, 0.74), (34, 30, 58), 0.18)
    k = Mat("000000", "000000", "000000", "000000", "000000")
    k.r = [deep, dark, mid, light, hi]
    k.out = out if out else _mix(darker(dark, 0.5), (30, 22, 40), 0.2)
    return k


def one(colour, out=None, spread=0.8):
    """A ramp from one colour."""
    c = colour
    return ramp(_mix(c, (255, 255, 255), 0.18), c, darker(c, spread), out)


def shifted(m):
    """The same material a tone darker: far legs, the far side."""
    k = Mat("000000", "000000", "000000", "000000", "000000")
    k.r = [darker(m.r[0], 0.85), m.r[0], m.r[1], m.r[2], m.r[3]]
    k.out = m.out
    return k


HOOF = ramp((96, 82, 70, 255), (62, 50, 44, 255), (40, 32, 28, 255))
CLAW = ramp((240, 232, 214, 255), (206, 196, 176, 255), (150, 140, 122, 255))
EAR_IN = ramp((240, 186, 176, 255), (214, 150, 144, 255), (168, 108, 106, 255))
NOSE_PINK = (224, 150, 150, 255)
WHITE = ramp((255, 255, 255, 255), (238, 234, 226, 255), (196, 188, 176, 255))


def recolour(cv, mask, tone, mat):
    """Paints mask in mat keeping each pixel's tone (markings that follow
    the form)."""
    m = mask & (cv.rgba[..., 3] >= 200)
    for k in range(5):
        cv.rgba[m & (tone == k)] = mat.r[k]
    cv.out[m] = mat.out


def line(cv, a, b, colour, only_solid=True):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for i in range(n):
        t = i / max(n - 1, 1)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        xi, yi = int(x), int(y)
        if 0 <= xi < cv.w and 0 <= yi < cv.h and (not only_solid or cv.rgba[yi, xi, 3] >= 200):
            cv.rgba[yi, xi] = colour


def shape(cv, mask, mat, cx, cy, rx, ry, bias=0.0, lo=1, hi=4, sep=True):
    """A form lit as one rounded mass; returns its tone map."""
    if sep:
        separate(cv, mask, mat.out)
    t = np.clip(lit_tone(cv, cx, cy, rx, ry, bias), lo, hi)
    cv.shaded(mask, t, mat.r, mat.out)
    return t


def limb(cv, pts, w0, w1, mat, sep=True, bias=0.0):
    path = bezier(pts, n=max(8, int(sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) * 1.5)))
    m, t, _ox, _oy, _al = tube(cv, path, w0, w1, mat.r, mat.out, bias=bias, draw=False)
    if sep:
        separate(cv, m, mat.out)
    t = np.clip(t, 1, 4)
    cv.shaded(m, t, mat.r, mat.out)
    return m, t


# ------------------------------------------------------------------ species
def materials(spec):
    fur = spec["fur"]
    coat = ramp(fur[0], fur[1], fur[2], spec["out"])
    belly = one(spec["belly"], coat.out, 0.84) if spec["belly"] else None
    horn = one(spec["horn_col"], None, 0.7)
    mane = one(spec["mane"], None, 0.7) if spec["mane"] else None
    return coat, belly, horn, mane


# ------------------------------------------------------------------ the beast
def draw(spec, p):
    cv = Canvas(F, F, GROUND + 1)
    rnd = random.Random(spec["seed"])
    coat, belly, horn, mane = materials(spec)
    far = shifted(coat)
    L, H, LL, W = spec["length"], spec["height"], spec["legs"], spec["leg_w"]
    marks = spec["marks"]
    lying = p["lying"]
    cx = 46 + p["bx"]
    # Long-necked beasts lunging would reach past the frame: hold them in.
    reach = cx + L // 2 + spec["neck"][0] + p["hx"] + spec["head"][0] // 2 + spec["snout"][0] + 5
    if reach > F - 2:
        cx -= reach - (F - 2)
    bottom = GROUND - LL + p["by"] if not lying else GROUND - 1
    top = bottom - H
    x0, x1 = cx - L // 2, cx + L // 2
    front_hip, hind_hip = x1 - max(3, L // 5), x0 + max(3, L // 5)
    cv.foot = GROUND
    cv.shadow(cx, max(4, L * 0.55 * p["shadow"]), ry=2.4, alpha=62, contact=False)
    cv.foot = GROUND + 1

    def leg(hip_x, index, is_far):
        foot_dx, lift, fold = p["legs"][index]
        mat = far if is_far else coat
        hind = index >= 2
        if fold and not lying:
            # Buckling: the knee drops forward, the shin folds back under.
            hip_y = bottom - min(5, H // 3)
            knee = (hip_x + (2.5 if not hind else -2.5), (hip_y + GROUND) / 2 + 1)
            limb(cv, [(hip_x, hip_y - 2), knee], W + 2.2, W + 0.6, mat, sep=not is_far)
            limb(cv, [knee, (hip_x + (-1.5 if not hind else 1.5), GROUND - 0.5)], W + 0.8, W, mat, sep=False)
            return
        if lying:
            y0 = bottom - 3
            m = polym(cv, [(hip_x - W / 2 - 0.5, y0), (hip_x + W / 2 + 1, y0), (hip_x + W / 2 + (3 if not hind else 0), GROUND + 1),
                           (hip_x - W / 2 - 1, GROUND + 1)])
            shape(cv, m, mat, hip_x - 1, y0, W + 2, 4, sep=not is_far)
            return
        hip_y = bottom - min(5, H // 3)
        foot_x = hip_x + foot_dx + (1 if is_far else 0)
        foot_y = GROUND - lift
        if spec.get("equine"):
            _equine_leg(cv, spec, marks, mat, hip_x, hip_y, foot_x, foot_y, W, hind, is_far)
            return
        knee_y = hip_y + (foot_y - hip_y) * (0.5 if hind else 0.58)
        knee_x = (hip_x + foot_x) / 2 + (-2.0 if hind else 0.6)
        thick = W + 2.6 if hind else W + 1.8
        shin = max(1.6, W - 0.2)
        # The upper leg: full where it joins the body, narrowing to the joint.
        limb(cv, [(hip_x + (1 if hind else 0), hip_y - 3), (knee_x, knee_y)], thick, shin + 1.0, mat, sep=not is_far)
        # The cannon down to the foot.
        m, t = limb(cv, [(knee_x, knee_y), ((knee_x + foot_x) / 2 + (0.6 if hind else 0), (knee_y + foot_y) / 2), (foot_x, foot_y - 1.2)],
                    shin + 0.8, shin, mat, sep=False)
        sock = spec["feet_col"] or ((42, 36, 32, 255) if "dark_legs" in marks else None)
        if sock:
            recolour(cv, m & (cv.YY > knee_y + 1), t, one(sock, None, 0.7))
        if "mud" in marks:
            recolour(cv, m & (cv.YY > foot_y - 5), t, one((70, 58, 36, 255), None, 0.7))
        fx0, fx1 = foot_x - shin / 2 - 0.4, foot_x + shin / 2 + 0.6
        if spec["feet"] == "hoof":
            hm = rect(cv, fx0, foot_y - 1.6, fx1 + 0.2, foot_y + 1)
            separate(cv, hm, HOOF.out)
            cv.fill(hm, (HOOF if not is_far else shifted(HOOF))[2], HOOF.out)
            tint(cv, hm & (cv.YY < foot_y - 0.6), HOOF[3])
        elif spec["feet"] == "paw":
            pm = ell(cv, foot_x + 0.6, foot_y - 0.4, shin / 2 + 1.1, 1.4)
            shape(cv, pm, mat, foot_x, foot_y - 1, shin, 2, sep=False)
        else:
            for k in range(3):
                px(cv, foot_x - shin / 2 + k * 1.2 + 1.2, foot_y, CLAW[3] if not is_far else CLAW[2])

    leg(front_hip - 2, 1, True)
    leg(hind_hip - 2, 3, True)
    tail_draw(cv, spec, p, coat, belly, mane, x0, top, H)
    # The near legs come out from under the body: the body's own edge is
    # the line where they join, so they never look stuck on.
    leg(front_hip, 0, False)
    leg(hind_hip, 2, False)

    # ---- the body: haunch, barrel and deep chest as one rounded mass.
    body = body_mask(cv, spec, x0, x1, top, bottom, L, H, rnd, hind_hip, lying)
    bcx, bcy = (x0 + x1) / 2 + 0.5, (top + bottom) / 2 + 0.5
    if "shell" in marks:
        bt = shape(cv, body, coat, bcx, bcy, L / 2, H / 2)
    else:
        separate(cv, body, coat.out)
        # The body as one lit mass: the back up to its highlight, the
        # flank's lower half turning down into shade.
        bt = np.clip(lit_tone(cv, bcx - L * 0.05, bcy, L / 2 + 1, H / 2 + 1, 0.08), 1, 4)
        if L >= 20 and "wool" not in marks and "shell" not in marks:
            # Haunch and shoulder read as their own rounded masses.
            hry = H / 2 + 0.5
            hcx = x0 + L * 0.24 + 0.5
            hm_ = ell(cv, hcx, top + hry, L * 0.22, hry * 0.92) & body
            th = np.clip(lit_tone(cv, hcx - 1, top + hry - 1, L * 0.22, hry, 0.05), 1, 4)
            bt = np.where(hm_, th, bt)
            scx = x1 - L * 0.22 + 0.5
            sm_ = ell(cv, scx, top + hry + 1, L * 0.17, hry * 0.8) & body
            ts = np.clip(lit_tone(cv, scx - 1, top + hry, L * 0.17, hry, 0.05), 1, 4)
            bt = np.where(sm_, ts, bt)
        # The line of the back catches the light; the underside turns away.
        top_edge = body & ~np.roll(body, 1, axis=0)
        bt = np.where(top_edge & (cv.XX < x1 - L * 0.15), 4, np.where(top_edge, 3, bt))
        under = body & ~np.roll(body, -2, axis=0)
        bt = np.where(under, np.minimum(bt, 1), bt)
        # The belly's own shadow one row deeper still, where it meets the
        # near legs' tops (the body sits over them).
        under3 = body & ~np.roll(body, -3, axis=0) & ~under
        bt = np.where(under3 & (bt >= 3), 2, bt)
        cv.shaded(body, bt, coat.r, coat.out)
        if belly is not None:
            bm = body & (cv.YY > bottom - H * 0.32) & (cv.XX > max(x0 + L * 0.22, hind_hip + W + 1)) & (cv.XX < x1 - L * 0.16)
            bm &= cv.YY <= bottom
            bm &= ell(cv, bcx + 1, bottom, L * 0.34, H * 0.36)
            recolour(cv, bm, np.clip(bt, 1, 2), belly)
    body_marks(cv, spec, body, bt, coat, x0, x1, top, bottom, rnd)
    if not ({"wool", "shell", "scales", "bands", "shag", "spines"} & set(marks)) and L >= 18:
        fur_strokes(cv, body, bt, coat, x0, x1, top, bottom, rnd)
    if spec["feet"] == "paw" and spec["neck"][0] >= 2 and L >= 20 and not lying:
        # A ruff of longer fur under the throat and down the chest.
        cx_r = x1 - L * 0.12
        for k in range(4):
            x = int(cx_r - k * 2)
            ys = np.nonzero(body[:, x])[0]
            if len(ys):
                yb = int(ys.max())
                for dy in range(1, 3 - (k % 2)):
                    if yb + dy < F and not body[yb + dy, x]:
                        cv.put(x, yb + dy, coat.r[2 if k < 2 else 1], coat.out)

    # ---- neck and head.
    nx, ny = spec["neck"]
    hw, hh = spec["head"]
    hx = x1 + nx + p["hx"] - (2 if lying else 0)
    hy = top - ny + p["hy"] + hh // 2 + (2 if lying else 0)
    neck_w = max(4, int(hh * 0.65))
    root_x = x1 - max(4, L // 4)
    nm = polym(cv, [(root_x - 1, top + 3), (root_x + neck_w - 1, top - 1), (hx + 2, hy - hh // 2 + 1), (hx + 2, hy + hh // 2 - 1),
                    (x1 - 1, top + H // 2), (root_x + 2, top + H // 2)])
    ncx, ncy = (root_x + hx) / 2 + 1, (top + hy) / 2
    nt = np.clip(lit_tone(cv, ncx, ncy, max(4, (hx - root_x) / 2 + 2), max(4, (top + H // 2 - hy) / 2 + 3), 0.1), 1, 4)
    # The neck runs into the body: no line between them, only behind it.
    solid_before = cv.rgba[..., 3] >= 200
    ring = np.zeros_like(nm)
    ring[1:, :] |= nm[:-1, :]
    ring[:-1, :] |= nm[1:, :]
    ring &= ~nm & solid_before & ~body
    cv.rgba[ring] = coat.out
    cv.shaded(nm, nt, coat.r, coat.out)
    if belly is not None and (nx > 2 or ny > 6):
        throat = nm & (cv.XX > root_x + neck_w) & (cv.YY > (top + hy) / 2 + 1)
        throat &= ~np.roll(nm, -3, axis=1) | ~np.roll(nm, -2, axis=0)
        recolour(cv, throat & ~(cv.YY < hy - 1), np.clip(nt + 1, 1, 3), belly)
    if mane is not None:
        # The mane lies along the top of the neck and over the withers,
        # ragged along its upper edge.
        crest = nm | (body & (cv.XX >= root_x - 4) & (cv.XX <= x1))
        ys_top = np.where(crest.any(axis=0), np.argmax(crest, axis=0), F)
        band = crest & (cv.YY < ys_top[None, :] + 3) & (cv.XX >= root_x - 4) & (cv.XX <= hx)
        mt = np.where(cv.YY <= ys_top[None, :], 4, np.where(cv.YY == ys_top[None, :] + 1, 3, 2))
        recolour(cv, band, mt, mane)
        for x in range(int(root_x) - 3, int(hx) - 1, 2):
            y = int(ys_top[x]) - 1
            if 0 <= y < F and cv.rgba[y, x, 3] < 200:
                cv.put(x, y, mane.r[3], mane.out)
    if "mane_ruff" in marks:
        for k in range(6):
            bump_m = ell(cv, root_x + k * 2 - 1, top + 2 + (k % 2), 3.2, 3)
            shape(cv, bump_m, coat, root_x + k * 2 - 2, top + 1, 3.2, 3, bias=0.25, lo=2)
    head_draw(cv, spec, p, hx, hy, coat, belly, horn, rnd)
    cv.outline()
    rim_light(cv)
    if spec["glow"]:
        g = spec["glow"]
        for _ in range(6):
            x, y = rnd.randrange(x0 + 2, x1 - 2), rnd.randrange(top + 1, bottom - 2)
            if body[y, x]:
                cv.rgba[y, x] = g
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    close_edges(cv)
    return cv.image()


def _equine_leg(cv, spec, marks, mat, hip_x, hip_y, foot_x, foot_y, W, hind, is_far):
    """A horse's leg, jointed as one: in front a muscled forearm down to the
    knee, behind a full gaskin down to the hock that points back; then a
    slim cannon, the round of the fetlock, a short pastern sloping forward
    and a hoof flared at the ground. Lit from the upper left."""
    span = foot_y - hip_y
    shin = max(1.4, W * 0.62)
    fet = (foot_x - 0.6, foot_y - 2.6)
    if hind:
        stifle = (hip_x + 1.8, hip_y + span * 0.22)
        hock = (foot_x - 2.0, hip_y + span * 0.56)
        # The gaskin: the thigh's full muscle swelling behind and tapering
        # to the point of the hock.
        limb(cv, [(hip_x + 0.5, hip_y - 3), stifle, (hock[0] + 0.4, hock[1] - 0.5)], W + 2.0, W - 0.2, mat, sep=not is_far)
        joint = hock
        # The point of the hock, a knob standing out behind.
        cv.put(int(hock[0] - 1), int(hock[1]), mat.r[2], mat.out)
    else:
        knee = (foot_x + 0.2 + (hip_x - foot_x) * 0.3, hip_y + span * 0.55)
        limb(cv, [(hip_x, hip_y - 3), (knee[0] + 0.3, hip_y + span * 0.28), knee], W + 1.4, W - 0.3, mat, sep=not is_far)
        joint = knee
    # The cannon: straight and slim from the joint to the fetlock.
    m, t = limb(cv, [joint, fet], shin + 0.3, shin, mat, sep=False)
    fm = ell(cv, fet[0] - 0.3, fet[1], shin / 2 + 0.75, 1.3)
    shape(cv, fm, mat, fet[0] - 0.8, fet[1] - 0.6, shin, 2, sep=False)
    m2, t2 = limb(cv, [fet, (foot_x + 0.9, foot_y - 1.4)], shin + 0.3, shin, mat, sep=False)
    sock = spec["feet_col"] or ((42, 36, 32, 255) if "dark_legs" in marks else None)
    if sock:
        sm = (m | m2 | fm) & (cv.YY > joint[1] + 2)
        recolour(cv, sm, np.clip(np.where(m, t, t2), 1, 4), one(sock, None, 0.7))
    # The hoof: narrow at the coronet, flared at the ground, its front
    # sloped; a lit wall and a dark sole edge.
    hx0 = foot_x - shin / 2 - 0.2
    hm = polym(cv, [(hx0, foot_y - 1.8), (hx0 + shin + 0.8, foot_y - 1.8), (hx0 + shin + 2.2, foot_y + 0.9), (hx0 - 0.8, foot_y + 0.9)])
    hoof = HOOF if not is_far else shifted(HOOF)
    separate(cv, hm, HOOF.out)
    cv.fill(hm, hoof[2], HOOF.out)
    tint(cv, hm & (cv.YY < foot_y - 0.6), hoof[3])
    tint(cv, hm & (cv.XX > hx0 + shin + 0.6), hoof[1])


def lean(spec):
    """Long-legged, light-built beasts: a tucked-up belly and lean thigh."""
    return spec["legs"] >= spec["height"] * 0.8 and "wool" not in spec["marks"] and "shell" not in spec["marks"]


def body_mask(cv, spec, x0, x1, top, bottom, L, H, rnd, hind_hip=None, lying=False):
    marks = spec["marks"]
    if "shell" in marks or L < 18:
        m = ell(cv, (x0 + x1) / 2 + 0.5, (top + bottom) / 2 + 0.5, L / 2 + 0.5, H / 2 + 0.5)
    else:
        hry = (bottom - 1 - top) / 2 + 0.5
        # A rounded rump, a deep chest a little forward and low, and the back
        # between them dipping a pixel behind the withers.
        haunch = ell(cv, x0 + L * 0.23 + 0.5, top + hry, L * 0.23 + 0.5, hry)
        chest = ell(cv, x1 - L * 0.24 + 0.5, (top + bottom) / 2 + 1.0, L * 0.24 + 0.5, (bottom - top + 1) / 2 + 0.5)
        barrel = rect(cv, x0 + L * 0.2, top + 1, x1 - L * 0.2 + 1, bottom)
        withers = ell(cv, x1 - L * 0.26 + 0.5, top + 1.0, L * 0.16, 2.0)
        m = haunch | chest | barrel | withers
        if lean(spec) and not lying:
            # The belly rises from the deep chest to a tuck before the thigh.
            tuck = max(1.0, H * 0.28)
            xa, xb = x0 + L * 0.3, x1 - L * 0.3
            line_y = bottom - tuck + (cv.XX - xa) / max(xb - xa, 1) * tuck
            m &= ~((cv.YY > line_y) & (cv.XX < xb) & (cv.XX > x0 + L * 0.18))
        else:
            # Heavier beasts: the belly sags a little between the legs.
            m |= ell(cv, (x0 + x1) / 2 + 0.5, bottom - 2, L * 0.3, 3)
        if hind_hip is not None and not lying and "wool" not in marks:
            # The thigh flows down out of the haunch into the hind leg.
            LL, W = spec["legs"], spec["leg_w"]
            depth = LL * (0.42 if lean(spec) else 0.28)
            if spec.get("equine"):
                # A horse's thigh: shallow, the back of it curving in under
                # the point of the buttock to the gaskin.
                depth = LL * 0.22
                thigh = polym(cv, [(x0 + 0.5, top + hry * 0.9), (x0 + L * 0.4, bottom - H * 0.3),
                                   (hind_hip + W / 2 + 0.8, bottom + depth * 0.6), (hind_hip + W / 2 - 0.5, bottom + depth),
                                   (hind_hip - W / 2 - 0.4, bottom + depth), (x0 + L * 0.1, bottom - 1.5), (x0 + 0.5, bottom - H * 0.3)])
            else:
                thigh = polym(cv, [(x0 + 0.5, top + hry * 0.9), (x0 + L * 0.42, bottom - H * 0.35),
                                   (hind_hip + W / 2 + 1.5, bottom + depth * 0.55), (hind_hip + W / 2 - 0.5, bottom + depth),
                                   (hind_hip - W / 2 - 1.0, bottom + depth), (x0 + 0.5, bottom - 1)])
            thigh &= ell(cv, hind_hip - 0.5, bottom - 1, L * 0.3, H * 0.55 + depth)
            m |= thigh
    if "hump" in marks:
        m |= ell(cv, x0 + L * 0.36 + 0.5, top + 0.5, L * 0.15 + 1, 6.5)
    if "wool" in marks:
        for k in range(int(x0) + 2, int(x1) - 1, 4):
            m |= ell(cv, k + 0.5, top + 1.5, 2.6, 2.4)
        for k in range(int(x0) + 4, int(x1) - 3, 5):
            m |= ell(cv, k + 0.5, bottom - 0.5, 2.6, 2.0)
        m |= ell(cv, x0 + 1.0, (top + bottom) / 2, 2.6, H / 2 - 1)
    m &= cv.YY <= GROUND + 1
    return m


def fur_strokes(cv, body, bt, coat, x0, x1, top, bottom, rnd):
    """Short strokes of the next darker tone laid along the coat (sloping
    back and down, as fur lies), staggered, kept off the edges, so the coat
    reads as fur rather than flat paint; never single specks."""
    inner = body & np.roll(body, 1, 0) & np.roll(body, -1, 0) & np.roll(body, 1, 1) & np.roll(body, -1, 1)
    inner &= np.roll(inner, 1, 0) & np.roll(inner, -1, 1)
    for r, y in enumerate(range(int(top) + 2, int(bottom) - 1, 3)):
        for x in range(int(x0) + 3 + (r % 2) * 3 + rnd.randrange(0, 2), int(x1) - 2, 6):
            if not (inner[y, x] and inner[y + 1, x - 1]):
                continue
            t = int(bt[y, x])
            if t < 2:
                continue
            c = coat.r[t - 1]
            cv.rgba[y, x] = c
            cv.rgba[y + 1, x - 1] = c


def body_marks(cv, spec, body, bt, coat, x0, x1, top, bottom, rnd):
    m = spec["marks"]
    L, H = x1 - x0, bottom - top
    fur = spec["fur"]

    def spot(x, y, colour, w=2):
        for dx in range(w):
            if body[int(y), int(x + dx)]:
                cv.rgba[int(y), int(x + dx)] = colour

    if "spots" in m or "stars" in m or "spore_spots" in m or "spots_bright" in m:
        col = {"stars": (255, 255, 255, 255), "spore_spots": (240, 160, 224, 255), "spots_bright": (255, 224, 112, 255)}.get(
            next((k for k in m if k.endswith("spots") or k == "stars"), ""), (246, 236, 220, 255))
        rows = (top + 3, top + 6, top + 8) if H >= 11 else (top + 3, top + 5)
        for r, y in enumerate(rows):
            for x in range(int(x0) + 5 + r * 2, int(x1) - 6 - r * 3, 5):
                spot(x + rnd.randrange(0, 2), y, col, 2 if r < 2 else 1)
    if "saddle" in m:
        sm = body & ell(cv, (x0 + x1) / 2 - L * 0.05, top + 1, L * 0.34, H * 0.42)
        recolour(cv, sm, np.clip(bt - 1, 0, 3), coat)
    if "patches" in m:
        pc = ramp((96, 80, 70, 255), (70, 56, 48, 255), (46, 36, 32, 255), coat.out)
        pm = (ell(cv, x0 + L * 0.27, top + H * 0.38, 5.5, 4.2) | ell(cv, x0 + L * 0.34, top + H * 0.55, 4, 3.2)
              | ell(cv, x1 - L * 0.33, top + H * 0.5, 4.4, 3.6) | ell(cv, x0 + L * 0.52, top + 1.5, 3.4, 2.4))
        recolour(cv, body & pm, np.clip(bt - 1, 0, 2), pc)
    if "wool" in m:
        for r, y in enumerate(range(int(top) + 3, int(bottom) - 1, 3)):
            for x in range(int(x0) + 2 + (r % 2) * 2, int(x1) - 1, 4):
                if body[y, x] and body[y + 1, x + 1]:
                    t = int(bt[y, x])
                    cv.rgba[y, x] = coat.r[min(4, t + 1)]
                    cv.rgba[y + 1, x + 1] = coat.r[max(1, t - 1)]
    if "stripes" in m or "faint_stripes" in m or "bands" in m:
        k_ = 1 if "faint_stripes" in m else 2
        for k in range(int(x0) + 4, int(x1) - 3, 5):
            sm = body & (np.abs((cv.XX - k) - (cv.YY - top) * 0.25) < 0.9) & (cv.YY < top + H * 0.72)
            recolour(cv, sm, np.clip(bt - k_, 0, 3), coat)
    if "rosettes" in m or "lynx_spots" in m:
        dark = coat.r[0]
        for r, y in enumerate(range(int(top) + 3, int(bottom) - 2, 4)):
            for x in range(int(x0) + 3 + (r % 2) * 3, int(x1) - 3, 6):
                if body[y, x] and body[y + 1, x + 1]:
                    cv.rgba[y, x] = dark
                    if "rosettes" in m:
                        cv.rgba[y + 1, x + 1] = dark
                        cv.rgba[y, x + 2] = dark if body[y, x + 2] else cv.rgba[y, x + 2]
    if "spines" in m:
        quill = ramp((236, 222, 196, 255), (120, 92, 64, 255), (64, 46, 30, 255))
        for k in range(int(x0) - 1, int(x1) + 1, 2):
            base_y = top + 3
            a = (k - (x0 + x1) / 2) / max(L / 2, 1)
            tip = (k + a * 3 - 2, top - 2 - (1 - abs(a)) * 2)
            line(cv, (k, base_y), tip, quill.r[1], only_solid=False)
            cv.out[int(base_y), max(0, min(F - 1, k))] = quill.out
            cv.rgba[int(tip[1]), int(tip[0])] = quill.r[4]
        for x in range(int(x0) + 1, int(x1), 3):
            for y in range(int(top) + 2, int(bottom) - 3, 3):
                if body[y, x]:
                    cv.rgba[y, x] = quill.r[1]
    if "shell" in m:
        shell = ramp((150, 134, 82, 255), (112, 96, 56, 255), (72, 60, 34, 255))
        sm = ell(cv, (x0 + x1) / 2 + 0.5, top + H * 0.42, L / 2 + 1.5, H * 0.62)
        sm &= cv.YY < bottom - 1
        st = shape(cv, sm, shell, (x0 + x1) / 2 - 2, top, L / 2, H * 0.6)
        for cxs in np.linspace(x0 + L * 0.2, x1 - L * 0.2, 3):
            scute = ell(cv, cxs + 0.5, top + H * 0.32, L * 0.13, H * 0.22) & sm
            ring_ = scute & ~ell(cv, cxs + 0.5, top + H * 0.32, L * 0.13 - 1, H * 0.22 - 1)
            recolour(cv, ring_, np.clip(st - 2, 0, 2), shell)
        rim = sm & (cv.YY > top + H * 0.75)
        recolour(cv, rim, np.clip(st - 1, 1, 3), shell)
        if "moss" in m:
            moss = ramp((150, 196, 88, 255), (96, 150, 60, 255), (58, 100, 44, 255))
            for k in range(int(x0) + 3, int(x1) - 3, 4):
                mm = ell(cv, k + rnd.random(), top - 0.5 + rnd.random(), 2.4, 1.6) & sm
                recolour(cv, mm, np.full(cv.XX.shape, 3 if k < (x0 + x1) / 2 else 2), moss)
    if "shag" in m:
        for k in range(int(x0) + 1, int(x1), 2):
            n = 4 + (k % 3)
            for j in range(n):
                y = int(bottom) - 2 + j
                if 0 <= y < F and cv.rgba[y, k, 3] < 200:
                    cv.rgba[y, k] = coat.r[1 if j < n - 1 else 0]
                    cv.out[y, k] = coat.out
                elif 0 <= y < F:
                    cv.rgba[y, k] = coat.r[1]
    if "thorns" in m or "spikes" in m:
        col = ramp((120, 160, 80, 255), (78, 112, 50, 255), (48, 72, 32, 255)) if "thorns" in m else \
            ramp((240, 112, 80, 255), (210, 70, 44, 255), (150, 40, 26, 255))
        step = 4 if "thorns" in m else 3
        for k in range(int(x0) + 2, int(x1) - 3, step):
            ys = np.nonzero(body[:, k])[0]
            if not len(ys):
                continue
            yt = ys.min()
            sp = polym(cv, [(k - 0.5, yt + 2), (k + 1, yt - (5 if "thorns" in m else 3)), (k + 2.5, yt + 2)])
            separate(cv, sp & ~body, col.out)
            cv.shaded(sp, np.where(cv.XX < k + 1, 3, 2), col.r, col.out)
    if "scales" in m:
        for r, y in enumerate(range(int(top) + 2, int(bottom) - 1, 3)):
            for x in range(int(x0) + 1 + (r % 2) * 2, int(x1) - 1, 4):
                if body[y, x] and body[y, x + 1]:
                    cv.rgba[y, x] = coat.r[max(1, int(bt[y, x]) - 1)]
                    cv.rgba[y, x + 1] = coat.r[max(1, int(bt[y, x]) - 1)]
    if "embers" in m or "void_marks" in m or "frost" in m:
        col = {"embers": (255, 144, 48, 255), "void_marks": (176, 106, 255, 255), "frost": (255, 255, 255, 255)}[
            next(k for k in ("embers", "void_marks", "frost") if k in m)]
        for k in range(5):
            x = int(x0 + 4 + k * (L - 8) / 4)
            y = int(top + 3 + (k * 3) % max(3, H - 6))
            line(cv, (x, y), (x + 2, y + 1), col)
    if "mud" in m:
        recolour(cv, body & (cv.YY > bottom - 4), bt, one((74, 60, 38, 255), None, 0.7))
    if "badger_stripe" in m:
        recolour(cv, body & (cv.YY < top + 2.5), np.full(cv.XX.shape, 3), WHITE)
    if "flank_stripe" in m:
        recolour(cv, body & (np.abs(cv.YY - (top + H * 0.55)) < 1) & (cv.XX > x0 + 3) & (cv.XX < x1 - 4),
                 np.full(cv.XX.shape, 2), one((106, 80, 56, 255), None, 0.7))
    if "scar" in m:
        line(cv, (x1 - L / 3, top + 2), (x1 - L / 3 + 4, top + 6), (176, 104, 104, 255))


def tail_draw(cv, spec, p, coat, belly, mane, x0, top, H):
    tdx, tdy = p["tail"]
    tail = spec["tail"]
    tx, ty = x0 + 1, top + max(2, H // 4)
    if tail == "fluffy":
        m = ell(cv, tx - 1.5 + tdx, ty + 0.5 + tdy, 3, 2.6)
        shape(cv, m, WHITE, tx - 2 + tdx, ty + tdy, 3, 2.6, bias=0.2, lo=2)
    elif tail == "short":
        limb(cv, [(tx + 1, ty + 1), (tx - 2 + tdx, ty + 2 + tdy)], 3.2, 2.2, coat)
    elif tail == "bushy":
        tip = (tx - 8 + tdx, ty + 9 + tdy)
        m, t = limb(cv, [(tx + 2, ty + 1), (tx - 5 + tdx, ty + 3 + tdy), tip], 4.6, 3.4, coat, bias=0.1)
        tm = m & ell(cv, tip[0], tip[1], 2.6, 2.6)
        recolour(cv, tm, t, belly or WHITE)
    elif tail == "thin":
        line(cv, (tx, ty), (tx - 3 + tdx, ty + 6 + tdy), coat.r[1], only_solid=False)
        line(cv, (tx - 3 + tdx, ty + 6 + tdy), (tx - 3 + tdx, ty + 10), coat.r[1], only_solid=False)
        for (x, y) in ((tx, ty), (tx - 3 + tdx, ty + 6 + tdy)):
            cv.out[int(y), int(x)] = coat.out
        tuft = ell(cv, tx - 3 + tdx, ty + 12, 2, 2.4)
        shape(cv, tuft, ramp(coat.r[2], coat.r[1], coat.r[0], coat.out), tx - 3, ty + 11, 2, 2.4)
        mask = np.zeros(cv.XX.shape, bool)
        for k in range(12):
            t = k / 11
            x = tx + (-3 + tdx) * min(1, t * 1.8)
            y = ty + (10 if t > 0.55 else (6 + tdy) * t * 1.8)
            if 0 <= int(y) < F and 0 <= int(x) < F:
                mask[int(y), int(x)] = True
        cv.out[mask] = coat.out
    elif tail == "curly":
        for (x, y) in ((tx + 1, ty + 1), (tx, ty), (tx - 1, ty), (tx - 2, ty + 1), (tx - 2, ty + 2), (tx - 1, ty + 3)):
            cv.put(x, y, coat.r[2], coat.out)
    elif tail in ("long", "long_thick"):
        w = 3.4 if tail == "long_thick" else 2.4
        limb(cv, [(tx + 2, ty + 2), (tx - 7 + tdx, ty + 6 + tdy), (tx - 13 + tdx, ty + 1 + tdy), (tx - 15 + tdx, ty - 3 + tdy)], w, w * 0.6, coat)
    elif tail == "flame":
        fl = [ramp((255, 238, 160, 255), (255, 176, 64, 255), (220, 96, 32, 255), (150, 50, 20, 255))]
        for k, (dx, dy, r_) in enumerate(((-3, -1, 2.6), (-6, -3, 2.2), (-8, -6, 1.6))):
            m = ell(cv, tx + dx + tdx, ty + dy + tdy, r_, r_ * 1.2)
            shape(cv, m, fl[0], tx + dx, ty + dy - 1, r_, r_, bias=0.3, lo=2)
    elif tail == "horse":
        # A horse's tail: set high, falling close behind the haunch.
        mm = mane or coat
        for k in range(2):
            limb(cv, [(tx + 1, ty + k), (tx - 3 + tdx, ty + 4 + k + tdy), (tx - 3 + tdx + k, ty + 12 + tdy)], 2.6, 1.8, mm, sep=(k == 0))
    elif tail == "flowing":
        mm = mane or coat
        for k in range(3):
            limb(cv, [(tx + 1, ty + k), (tx - 6 + tdx, ty + 6 + k + tdy), (tx - 5 + tdx + k, ty + 14 + tdy)], 2.6, 1.6, mm, sep=(k == 0))


# ------------------------------------------------------------------ the head
def head_draw(cv, spec, p, hx, hy, coat, belly, horn, rnd):
    marks = spec["marks"]
    hw, hh = spec["head"]
    sl, sh = spec["snout"]
    x0, y0 = hx - hw // 2, hy - hh // 2
    flick = p["ear"]
    ears = spec["ears"]
    # Ears and horns behind the head.
    if ears in ("pointy", "big_pointy", "tufted", "neat"):
        # "neat": a horse's small upright ears.
        tall = {"pointy": 6, "neat": 4}.get(ears, 8)
        em = polym(cv, [(x0 + 0.5, y0 + 2.5), (x0 + 2 - flick, y0 - tall), (x0 + 3, y0 - tall + 1), (x0 + 5.5, y0 + 1.5)])
        et = shape(cv, em, coat, x0 + 2, y0 - tall / 2, 3, tall / 2 + 1)
        inner = polym(cv, [(x0 + 2, y0 + 1), (x0 + 2.5 - flick, y0 - tall + 2.5), (x0 + 4, y0 + 1)]) & em
        recolour(cv, inner, np.clip(et, 1, 3), EAR_IN if ears not in ("tufted", "neat") else shifted(coat))
        if ears == "tufted":
            cv.put(x0 + 2 - flick, y0 - tall - 1, coat.r[0], coat.out)
            cv.put(x0 + 2 - flick, y0 - tall - 2, coat.r[0], coat.out)
    elif ears == "round":
        em = ell(cv, x0 + 2.5, y0 - 0.5, 2.8, 2.6)
        shape(cv, em, coat, x0 + 2, y0 - 1, 3, 3)
        tint(cv, ell(cv, x0 + 2.5, y0 - 0.2, 1.3, 1.2), coat.r[1])
    elif ears == "long":
        em = polym(cv, [(x0 + 0.5, y0 + 2), (x0 - 1.5 - flick, y0 - 9), (x0 - 0.5 - flick, y0 - 11.5), (x0 + 2 - flick, y0 - 11.5), (x0 + 4.5, y0 + 1)])
        et = shape(cv, em, coat, x0 + 1, y0 - 5, 3, 7)
        recolour(cv, polym(cv, [(x0 + 1, y0), (x0 - flick, y0 - 9), (x0 + 1.5 - flick, y0 - 9.5), (x0 + 3, y0)]) & em, np.clip(et, 1, 3), EAR_IN)
    elif ears in ("floppy", "side"):
        drop = 4 if ears == "floppy" else 1
        em = polym(cv, [(x0 + 1, y0 + 1), (x0 - 4, y0 + drop - flick), (x0 - 3.5, y0 + drop + 2.5), (x0 + 2.5, y0 + 3.5)])
        shape(cv, em, shifted(coat) if ears == "floppy" else coat, x0 - 1, y0 + drop, 3, 3)
    elif ears == "tiny":
        shape(cv, ell(cv, x0 + 2, y0 + 0.2, 1.4, 1.3), coat, x0 + 2, y0, 1.5, 1.5)
    horns = spec["horns"]
    if horns in ("antlers", "broad_antlers"):
        span = 9 if horns == "antlers" else 12
        w = 2.2 if horns == "antlers" else 2.8
        limb(cv, [(x0 + 4, y0 + 1), (x0 + 1.5, y0 - span * 0.6), (x0 - 3, y0 - span - 2)], w + 0.4, w * 0.7, horn)
        for k in (3, 6, 9)[: 3 if horns == "broad_antlers" else 2]:
            limb(cv, [(x0 + 3.2 - k / 3, y0 - k + 0.5), (x0 + 6 - k / 3, y0 - k - 3)], 1.8, 1.2, horn, sep=False)
        if horns == "broad_antlers":
            pm = polym(cv, [(x0 - 2, y0 - span - 1), (x0 - 8.5, y0 - span + 0.5), (x0 - 8, y0 - span - 5), (x0 - 3, y0 - span - 4)])
            shape(cv, pm, horn, x0 - 5, y0 - span - 3, 4, 3)
    elif horns == "curved":
        limb(cv, [(x0 + 4, y0 + 1), (x0 + 2, y0 - 5), (x0 - 3, y0 - 6.5), (x0 - 5, y0 - 3)], 3, 1.6, horn)
    elif horns == "ram":
        rm = ell(cv, x0 + 2.5, y0 + 2.5, 4.4, 4.2)
        rt = shape(cv, rm, horn, x0 + 2, y0 + 2, 4.4, 4.2)
        ring_ = rm & ~ell(cv, x0 + 2.6, y0 + 2.8, 2.6, 2.4)
        recolour(cv, rm & ~ring_, np.clip(rt - 2, 0, 2), horn)
        for a in np.linspace(0, math.tau, 10):
            xx, yy = x0 + 2.5 + 3.4 * math.cos(a), y0 + 2.5 + 3.3 * math.sin(a)
            if (int(a * 10)) % 2 == 0 and rm[int(yy), int(xx)]:
                cv.rgba[int(yy), int(xx)] = horn.r[1]
    elif horns == "short":
        limb(cv, [(x0 + 3, y0 + 1), (x0 + 1.5, y0 - 3.5)], 2.8, 1.6, horn)
    elif horns == "straight":
        limb(cv, [(x0 + 4, y0 + 0.5), (x0 + 0.5, y0 - 11)], 2.6, 1.4, horn)
        for k in range(3):
            px(cv, x0 + 3 - k * 1.1, y0 - 2 - k * 3, horn.r[1])
    elif horns == "ox":
        limb(cv, [(x0 + 3, y0 + 0.5), (x0 - 2, y0 + 2.5), (x0 - 5, y0 - 1.5)], 3.6, 1.6, horn)
    elif horns == "crest":
        crest = one(spec["horn_col"], None, 0.7)
        for k in range(3):
            cm = polym(cv, [(x0 + k * 3, y0 + 1.5), (x0 + k * 3 + 1, y0 - 5 + k), (x0 + k * 3 + 3.5, y0 + 1.5)])
            shape(cv, cm, crest, x0 + k * 3 + 1, y0 - 2, 2, 3)
    elif horns == "mushrooms":
        stalk = ramp((248, 240, 226, 255), (232, 220, 200, 255), (190, 176, 150, 255))
        for (dx, h) in ((1, 7), (5, 5)):
            limb(cv, [(x0 + dx + 0.5, y0 + 0.5), (x0 + dx + 0.5, y0 - h + 0.5)], 1.6, 1.4, stalk)
            cap = ell(cv, x0 + dx + 0.5, y0 - h - 0.5, 3.2, 2.2) & (cv.YY < y0 - h + 1)
            shape(cv, cap, horn, x0 + dx, y0 - h - 1, 3, 2.2)
            cv.posts.append((int(x0 + dx - 1), int(y0 - h - 1), (255, 255, 255, 255)))
    # The head and snout as one form.
    head_m = ell(cv, x0 + hw / 2 + 0.5, y0 + hh / 2 + 0.5, hw / 2 + 0.4, hh / 2 + 0.4)
    sx0 = x0 + hw - 3
    if sl >= sh + 2:
        # A long muzzle tapers from the brow to a rounded nose, the jaw
        # running straight back underneath.
        tip_x = sx0 + sl + 2.5
        snout_m = polym(cv, [(sx0 - 0.5, y0 + hh * 0.25), (tip_x - 1.0, y0 + hh - sh - 0.2), (tip_x + 0.5, y0 + hh - sh + 0.8),
                             (tip_x + 0.5, y0 + hh - 0.6), (sx0 - 0.5, y0 + hh + 0.4)])
        snout_m |= ell(cv, tip_x - 0.6, y0 + hh - sh / 2 - 0.1, 1.4, sh / 2 + 0.3)
    else:
        snout_m = ell(cv, sx0 + (sl + 3) / 2 + 0.5, y0 + hh - sh / 2 - 0.1, (sl + 3) / 2 + 0.3, sh / 2 + 0.6)
    hm = head_m | snout_m
    ht = shape(cv, hm, coat, x0 + hw / 2 + 2, y0 + hh / 2, (hw + sl) / 2 + 1, hh / 2 + 1, bias=0.12)
    if "dark_face" in marks:
        recolour(cv, hm, ht, ramp((84, 72, 64, 255), (62, 52, 46, 255), (42, 34, 30, 255), coat.out))
    snout_mat = belly
    if "muzzle" in marks:
        snout_mat = ramp((214, 184, 140, 255), (190, 158, 116, 255), (150, 120, 84, 255), coat.out)
    elif "mask_light" in marks:
        snout_mat = ramp((246, 248, 250, 255), (228, 230, 236, 255), (184, 190, 200, 255), coat.out)
    if snout_mat is not None and "dark_face" not in marks:
        # The pale muzzle is the lower jaw and chin, rising to the nose tip.
        jaw_top = y0 + hh - sh * 0.5 - (cv.XX - sx0) / max(sl + 3, 1) * sh * 0.35
        recolour(cv, snout_m & (cv.XX > sx0 + 0.5) & (cv.YY > jaw_top), np.clip(ht, 2, 4), snout_mat)
    if "blaze" in marks:
        bm = np.abs((cv.YY - (y0 + 1)) - (cv.XX - (x0 + hw / 2 + 1)) * ((hh - 3) / max(sl + hw / 2 - 1, 1))) < 1.1
        recolour(cv, hm & bm & (cv.YY < y0 + hh - 1), np.full(cv.XX.shape, 4), WHITE)
    if "badger_stripe" in marks:
        recolour(cv, hm & (np.abs(cv.YY - (y0 + hh * 0.45)) < 1.2) & (cv.XX < sx0 + sl), np.full(cv.XX.shape, 3), WHITE)
    if "beard" in marks:
        bd = polym(cv, [(sx0 + 0.5, y0 + hh - 0.5), (sx0 + 2.5, y0 + hh + 4.5), (sx0 + 4.5, y0 + hh - 0.5)])
        shape(cv, bd, coat, sx0 + 2, y0 + hh + 2, 2, 3, lo=1, hi=3)
    if horns == "tusks":
        tusk = ramp((252, 246, 230, 255), (236, 226, 204, 255), (190, 176, 150, 255))
        line(cv, (sx0 + sl - 1, y0 + hh), (sx0 + sl + 1, y0 + hh - 3), tusk.r[3], only_solid=False)
        cv.out[int(y0 + hh), int(sx0 + sl - 1)] = tusk.out
    if horns == "unicorn":
        um = polym(cv, [(hx + 0.5, y0 + 1.5), (hx + 7.5, y0 - 11), (hx + 4.5, y0 + 1.5)])
        ut = shape(cv, um, horn, hx + 3, y0 - 4, 3, 7, lo=2)
        for k in range(4):
            px(cv, hx + 2.6 + k * 0.9, y0 - 1 - k * 2.6, horn.r[1])
        _ = ut
    # Nose, mouth, eye.
    nose = NOSE_PINK if "pink_nose" in marks else darker(coat.r[0], 0.7)
    nx_, ny_ = sx0 + sl + 2, y0 + hh - sh
    px(cv, nx_, ny_, nose)
    px(cv, nx_, ny_ + 1, nose)
    px(cv, nx_ - 1, ny_, coat.r[4] if "pink_nose" not in marks else nose)
    if p["mouth"]:
        line(cv, (sx0 + 1, y0 + hh - 1), (sx0 + sl + 1, y0 + hh - 1), (52, 24, 24, 255))
        cv.put(sx0 + sl, y0 + hh, (200, 80, 80, 255), (120, 40, 40, 255))
    else:
        line(cv, (sx0 + 2, y0 + hh - 0.5), (sx0 + sl, y0 + hh - 0.5), coat.r[1])
    ex, ey = x0 + hw // 2 + 1, y0 + hh // 2 - 1
    eye = spec["eye"]
    if p["eye"] == "open":
        big = hw >= 11
        for dx in range(2 if big else 1):
            px(cv, ex + dx, ey, eye)
            px(cv, ex + dx, ey + 1, eye)
        shine = (255, 255, 255, 255) if eye[0] < 120 else _mix(eye, (255, 255, 255, 255), 0.6)
        px(cv, ex + (1 if big else 0), ey, shine)
        # A brow of darker coat over the eye.
        px(cv, ex - 1, ey - 1, coat.r[1])
        if big:
            px(cv, ex, ey - 1, coat.r[1])
    elif p["eye"] == "shut":
        line(cv, (ex - 1, ey + 1), (ex + 1, ey + 1), coat.r[0])
    else:
        for (dx, dy) in ((-1, 0), (1, 2), (0, 1), (1, 0), (-1, 2)):
            px(cv, ex + dx, ey + dy, coat.r[0])


# ------------------------------------------------------------------ edges
def _lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def close_edges(cv):
    """Every pixel on the silhouette's edge ends darker than the colour
    just inside it (tips, tails and claws laid on after the outline), in
    its own material's outline tone, never black round a light colour."""
    a = cv.rgba
    h, w = a.shape[:2]
    solid = a[..., 3] >= 200
    fixes = []
    for y in range(h):
        for x in range(w):
            if not solid[y, x]:
                continue
            nb = [(x + dx, y + dy, dx, dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if all(0 <= xx < w and 0 <= yy < h and solid[yy, xx] for xx, yy, _, _ in nb):
                continue
            inner = [a[yy, xx, :3] for xx, yy, dx, dy in nb
                     if 0 <= xx < w and 0 <= yy < h and solid[yy, xx]
                     and 0 <= xx + dx < w and 0 <= yy + dy < h and solid[yy + dy, xx + dx]]
            if not inner:
                continue
            li = max(_lum(c) for c in inner)
            lp = _lum(a[y, x])
            if lp > li * 0.92 + 4 or (lp < 26 and li > 70):
                o = tuple(int(v) for v in cv.out[y, x][:3])
                lo = _lum(o)
                if not (lo <= li * 0.92 + 4 and (lo >= 26 or li <= 70)):
                    base = max(inner, key=_lum)
                    o = tuple(int(v * 0.62) for v in base)
                    if _lum(o) < 26 and li > 70:
                        o = tuple(int(v * 0.72) for v in base)
                fixes.append((y, x, o))
    for y, x, o in fixes:
        a[y, x] = o + (255,)


# ------------------------------------------------------------------ palette
def reduce_sheet(frames, limit=22):
    """Keeps every frame within the colour budget: while a frame has more
    than `limit` colours, the least used of its colours (counted over the
    whole sheet) is merged into the nearest other colour, everywhere, so
    all frames keep the same palette and nothing flickers."""
    arrs = [np.array(f) for f in frames]
    keyed = [a[..., 0].astype(np.int64) << 24 | a[..., 1].astype(np.int64) << 16 | a[..., 2].astype(np.int64) << 8 | a[..., 3] for a in arrs]
    remap = {}

    def find(c):
        while c in remap:
            c = remap[c]
        return c
    while True:
        sets, usage = [], {}
        for k in keyed:
            vals, counts = np.unique(k[(k & 255) >= 200], return_counts=True)
            cs = set()
            for v, n in zip(vals.tolist(), counts.tolist()):
                c = find(v)
                cs.add(c)
                usage[c] = usage.get(c, 0) + n
            sets.append(cs)
        over = [cs for cs in sets if len(cs) > limit]
        if not over:
            break
        pool = set().union(*over)
        # Only opaque colours are merged; shadows keep their own alpha.
        cands = [c for c in pool if (c & 255) >= 200]
        others_all = [c for c in usage if (c & 255) >= 200]
        if not cands or len(others_all) < 2:
            break
        victim = min(cands, key=lambda c: usage[c])
        vr, vg, vb = victim >> 24 & 255, victim >> 16 & 255, victim >> 8 & 255
        others = [c for c in usage if c != victim and (c & 255) >= 200]
        target = min(others, key=lambda c: (2 * ((c >> 24 & 255) - vr) ** 2 + 4 * ((c >> 16 & 255) - vg) ** 2 + 3 * ((c >> 8 & 255) - vb) ** 2))
        remap[victim] = target
    if not remap:
        return frames
    out = []
    for a, k in zip(arrs, keyed):
        a = a.copy()
        for v in np.unique(k).tolist():
            t = find(v)
            if t != v:
                a[k == v] = (t >> 24 & 255, t >> 16 & 255, t >> 8 & 255, t & 255)
        out.append(Image.fromarray(a, "RGBA"))
    return out


# ------------------------------------------------------------------ preview
def preview(out, names=None, zoom=3):
    import generate_beasts as GB
    import monsters
    names = names or [n for n in GB.SPECIES if n not in monsters.NAMES]
    per = 6
    rows = (len(names) + per - 1) // per
    sheet = Image.new("RGBA", (per * F, rows * (F + 10)), (76, 102, 62, 255))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        spec = GB.SPECIES[n]
        x, y = (i % per) * F, (i // per) * (F + 10)
        img = draw(spec, GB.ANIMS["idle"][0])
        sheet.alpha_composite(img.crop((0, 20, F, F)), (x, y + 20))
        d.text((x + 4, y + 2), n, fill="white")
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        zoom = 2
        if "--zoom" in args:
            i = args.index("--zoom")
            zoom = int(args[i + 1])
            args = args[:i] + args[i + 2:]
        preview(args[1], args[2:] or None, zoom)
