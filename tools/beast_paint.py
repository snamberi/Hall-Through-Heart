#!/usr/bin/env python3
"""The four-legged animals, redrawn: real anatomy instead of stacked shapes.

The species and poses still come from tools/generate_beasts.py (colours,
proportions, ears, horns, tails, markings, every frame of every row), and
the sheets keep their size and cells. What changed is how each beast is
built and lit:

- body and neck are one flowing outline traced through the landmarks of a
  real animal: rump, croup, the dip of the loin, the withers, the crest of
  the neck to the poll, the throat, the brisket, the girth, the belly (tucked
  up on light runners, sagging on heavy grazers), the stifle and the buttock;
- legs are jointed: elbow, forearm, knee, cannon, fetlock and pastern in
  front; stifle, a muscled gaskin, a hock that points backward, cannon and
  fetlock behind; hooves are wedges that flare at the ground, paws have
  toes and claws;
- the head is a profile, not an oval with a snout: poll, forehead, the stop
  before the muzzle, the bridge of the nose, nostril, lip, chin and the
  round of the jaw, with an eye under a brow and a catch-light in it;
- every part is lit as a rounded volume from the upper left (its depth from
  its own outline), banded into the material's five tones and cleaned so
  the tones lie in solid clusters, never single specks;
- fur coats break their outline in clumps along the back, belly and chest.

Ears, horns, antlers, tails and markings keep their designs, drawn on the
new forms (tools/animals_own.py holds the shared materials and those parts).
"""
import math
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import animals_own as A  # noqa: E402
from animals_own import (F, GROUND, HOOF, CLAW, EAR_IN, NOSE_PINK, WHITE, ramp, one, shifted, recolour, line,  # noqa: E402
                         shape, limb, materials, tail_draw, body_marks, close_edges, _mix, lean)
from trees_own import Canvas, darker, separate, rim_light  # noqa: E402
from decor_own import rect, polym, ell, tint, px  # noqa: E402

try:
    from scipy import ndimage as _nd
except ImportError:  # pragma: no cover - the venv has scipy
    _nd = None

LIGHT = np.array([-0.52, -0.70, 0.49])
LIGHT = LIGHT / np.linalg.norm(LIGHT)


# ------------------------------------------------------------------ outline
def spline(pts, closed=True, n=6):
    """Catmull-Rom through the points: a smooth outline."""
    pts = [tuple(map(float, p)) for p in pts]
    if closed:
        P = [pts[-1]] + pts + pts[:2]
    else:
        P = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        seg = max(2, int(math.dist(p1, p2) * n / 4) + 1)
        for k in range(seg):
            t = k / seg
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3) for j in range(2)))
    if not closed:
        out.append(pts[-1])
    return out


def smooth_mask(cv, pts):
    return polym(cv, spline(pts))


# ------------------------------------------------------------------ light
def volume(mask, bias=0.0, flat=1.0, lo=1, hi=4, squash=1.0):
    """The tone of each pixel of a rounded form lit from the upper left.
    Depth comes from the form's own outline (a dome over its distance
    field), so a thin leg turns quickly and a barrel slowly. Tones are
    banded and cleaned into clusters."""
    t = np.full(mask.shape, lo, int)
    if not mask.any() or _nd is None:
        return t
    d = _nd.distance_transform_edt(mask)
    R = max(1.5, d.max())
    z = np.sqrt(np.clip(R * R - (R - np.minimum(d, R)) ** 2, 0, None)) * flat
    gy, gx = np.gradient(z)
    gy = gy * squash
    n = np.stack([-gx, -gy, np.ones_like(z)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    s = (n @ LIGHT) + bias
    # five tones: deep, dark, mid, light, highlight
    edges = [0.20, 0.42, 0.66, 0.88]
    tone = np.digitize(s, edges)
    tone = np.clip(tone, lo, hi)
    tone = _clean(tone, mask)
    t[mask] = tone[mask]
    return t


def _clean(tone, mask, passes=2):
    """Each pixel takes the tone most of its neighbours have (inside the
    form), so tones lie in clusters with clean edges."""
    if _nd is None:
        return tone
    out = tone.copy()
    for _ in range(passes):
        best, best_n = out.copy(), np.zeros(out.shape)
        for k in range(5):
            cnt = _nd.convolve(((out == k) & mask).astype(float), np.ones((3, 3)), mode="constant")
            take = cnt > best_n + 0.5
            best[take] = k
            best_n = np.maximum(best_n, cnt)
        same = np.zeros(out.shape)
        for k in range(5):
            same += np.where(out == k, _nd.convolve(((out == k) & mask).astype(float), np.ones((3, 3)), mode="constant"), 0)
        # A pixel with 2 or fewer like neighbours (itself included) joins
        # the majority; others stay.
        lone = mask & (same <= 2)
        out[lone] = best[lone]
    return out


def paint(cv, mask, mat, bias=0.0, lo=1, hi=4, sep=True, flat=1.0, squash=1.0):
    if sep:
        separate(cv, mask, mat.out)
    t = volume(mask, bias=bias, lo=lo, hi=hi, flat=flat, squash=squash)
    cv.shaded(mask, t, mat.r, mat.out)
    return t


# ------------------------------------------------------------------ legs
def leg_mask(cv, joints):
    """A leg from its joints, top to bottom: (x, y, front half-width, back
    half-width). The front edge and the back edge are each a smooth curve."""
    front = [(x + wf, y) for x, y, wf, wb in joints]
    back = [(x - wb, y) for x, y, wf, wb in joints]
    edge = spline(front, closed=False, n=5) + spline(back[::-1], closed=False, n=5)
    return polym(cv, edge)


def draw(spec, p):
    cv = Canvas(F, F, GROUND + 1)
    rnd = random.Random(spec["seed"])
    coat, belly, horn, mane = materials(spec)
    far = shifted(coat)
    L, H, LL, W = spec["length"], spec["height"], spec["legs"], spec["leg_w"]
    marks = spec["marks"]
    lying = p["lying"]
    furry = "shag" in marks or "mane_ruff" in marks or (spec["feet"] == "paw" and spec["height"] >= 18)
    cx = 46 + p["bx"]
    reach = cx + L // 2 + spec["neck"][0] + p["hx"] + spec["head"][0] // 2 + spec["snout"][0] + 5
    if reach > F - 2:
        cx -= reach - (F - 2)
    bottom = GROUND - LL + p["by"] if not lying else GROUND - 1
    top = bottom - H
    x0, x1 = cx - L // 2, cx + L // 2
    front_hip, hind_hip = x1 - max(3, L // 5), x0 + max(3, L // 5)
    cv.foot = GROUND
    cv.shadow(cx + 1, max(5, L * 0.6 * p["shadow"]), ry=2.8, alpha=78, contact=True)
    cv.foot = GROUND + 1
    heavy = not lean(spec)
    hw, hh = spec["head"]
    nx, ny = spec["neck"]
    hx = x1 + nx + p["hx"] - (2 if lying else 0)
    hy = top - ny + p["hy"] + hh // 2 + (2 if lying else 0)

    def leg(hip_x, index, is_far):
        foot_dx, lift, fold = p["legs"][index]
        mat = far if is_far else coat
        hind = index >= 2
        hw_ = W / 2.0
        if fold and not lying:
            hip_y = bottom - min(5, H // 3)
            knee = (hip_x + (2.5 if not hind else -2.5), (hip_y + GROUND) / 2 + 1)
            limb(cv, [(hip_x, hip_y - 2), knee], W + 2.2, W + 0.6, mat, sep=not is_far)
            limb(cv, [knee, (hip_x + (-1.5 if not hind else 1.5), GROUND - 0.5)], W + 0.8, W, mat, sep=False)
            return
        if lying:
            # Folded under: the forearm laid forward, the hind cannon tucked.
            y0 = bottom - 3
            if hind:
                m = smooth_mask(cv, [(hip_x - hw_ - 2, y0), (hip_x + hw_ + 2, y0 - 1), (hip_x + hw_ + 3, GROUND - 1),
                                     (hip_x + hw_ + 6, GROUND + 0.5), (hip_x - hw_ - 1, GROUND + 0.6)])
            else:
                m = smooth_mask(cv, [(hip_x - hw_ - 0.5, y0), (hip_x + hw_ + 1, y0), (hip_x + hw_ + 5, GROUND - 1),
                                     (hip_x + hw_ + 5, GROUND + 0.6), (hip_x - hw_ - 1, GROUND + 0.6)])
            paint(cv, m, mat, sep=not is_far)
            return
        hip_y = bottom - min(5, H // 3)
        foot_x = hip_x + foot_dx + (1 if is_far else 0)
        foot_y = GROUND - lift - 1
        span = foot_y - hip_y
        if hind:
            # Stifle forward under the flank, the gaskin's muscle behind,
            # the hock pointing back, the cannon down to the fetlock.
            hock_y = hip_y + span * 0.58
            hock_x = (hip_x + foot_x) / 2 - 1.6
            joints = [(hip_x + 1, hip_y - 4, hw_ + 1.9, hw_ + 2.1),
                      (hip_x + 0.8, bottom + 0.5, hw_ + 1.0, hw_ + 1.7),
                      ((hip_x + hock_x) / 2 - 0.2, (bottom + hock_y) / 2 + 0.5, hw_ + 0.2, hw_ + 1.0),
                      (hock_x, hock_y, hw_ - 0.1, hw_ + 0.7),
                      (hock_x + 0.6, hock_y + 1.5, hw_ - 0.3, hw_ + 0.0),
                      ((hock_x + foot_x) / 2 + 0.4, (hock_y + foot_y) / 2, hw_ - 0.3, hw_ - 0.3),
                      (foot_x, foot_y - 2.6, hw_ + 0.1, hw_ + 0.1),
                      (foot_x + 0.4, foot_y - 0.8, hw_ - 0.1, hw_ - 0.3)]
        else:
            # Elbow behind under the chest, the forearm tapering to the
            # knee, the cannon straight, the fetlock and the sloped pastern.
            knee_y = hip_y + span * 0.6
            knee_x = (hip_x + foot_x) / 2 + 0.4
            joints = [(hip_x, hip_y - 4, hw_ + 1.4, hw_ + 1.4),
                      (hip_x - 0.2, bottom + 0.5, hw_ + 0.7, hw_ + 1.2),
                      ((hip_x + knee_x) / 2, (bottom + knee_y) / 2, hw_ + 0.2, hw_ + 0.3),
                      (knee_x, knee_y, hw_ + 0.2, hw_ + 0.2),
                      (knee_x + 0.1, knee_y + 1.6, hw_ - 0.3, hw_ - 0.3),
                      ((knee_x + foot_x) / 2, (knee_y + foot_y) / 2 + 0.5, hw_ - 0.35, hw_ - 0.35),
                      (foot_x - 0.2, foot_y - 2.6, hw_ + 0.1, hw_ + 0.1),
                      (foot_x + 0.5, foot_y - 0.8, hw_ - 0.1, hw_ - 0.3)]
        m = leg_mask(cv, joints) & (cv.YY <= foot_y)
        t = paint(cv, m, mat, sep=not is_far, squash=0.6)
        sock = spec["feet_col"] or ((42, 36, 32, 255) if "dark_legs" in marks else None)
        lower = m & (cv.YY > (hip_y + span * 0.6))
        if sock:
            recolour(cv, lower, t, one(sock, None, 0.7))
        if "mud" in marks:
            recolour(cv, m & (cv.YY > foot_y - 5), t, one((70, 58, 36, 255), None, 0.7))
        # The foot.
        if spec["feet"] == "hoof":
            hm = polym(cv, [(foot_x - hw_ - 0.2, foot_y - 2.0), (foot_x + hw_ + 0.6, foot_y - 2.0),
                            (foot_x + hw_ + 1.6, foot_y + 1.0), (foot_x - hw_ - 0.6, foot_y + 1.0)])
            hmat = HOOF if not is_far else shifted(HOOF)
            separate(cv, hm, HOOF.out)
            ht = np.where(cv.XX < foot_x, 3, 2)
            ht = np.where(cv.YY >= foot_y, 1, ht)
            cv.shaded(hm, ht, hmat.r, HOOF.out)
        elif spec["feet"] == "paw":
            pm = smooth_mask(cv, [(foot_x - hw_ - 0.6, foot_y - 2.2), (foot_x + hw_ + 0.4, foot_y - 2.6),
                                  (foot_x + hw_ + 2.0, foot_y - 0.6), (foot_x + hw_ + 1.6, foot_y + 0.8),
                                  (foot_x - hw_ - 0.6, foot_y + 0.8)])
            paint(cv, pm, mat, sep=False, squash=0.5)
            # Toes: the joins between them a tone deeper, claws at the tip.
            for k in range(2):
                tx_ = int(foot_x + k * 1.6 + 0.5)
                if pm[int(foot_y), min(F - 1, tx_)]:
                    cv.rgba[int(foot_y), tx_] = mat.r[1]
            px(cv, foot_x + hw_ + 1.6, foot_y + 0.4, CLAW[3] if not is_far else CLAW[2])
            px(cv, foot_x + hw_ + 0.2, foot_y + 0.6, CLAW[2] if not is_far else CLAW[1])
        else:
            for k in range(3):
                px(cv, foot_x - hw_ + k * 1.2 + 1.2, foot_y + 1, CLAW[3] if not is_far else CLAW[2])

    # ---- far legs, tail, near legs, then the body over their tops.
    leg(front_hip - 2, 1, True)
    leg(hind_hip - 2, 3, True)
    tail_draw(cv, spec, p, coat, belly, mane, x0, top, H)
    leg(front_hip, 0, False)
    leg(hind_hip, 2, False)

    # ---- the body and neck: one outline through the landmarks.
    body, neck = body_outline(cv, spec, p, x0, x1, top, bottom, L, H, LL, W, hind_hip, hx, hy, hw, hh, lying, heavy)
    whole = body | neck
    separate(cv, whole, coat.out)
    bt = volume(whole, bias=0.04, lo=1, hi=4, squash=1.15)
    if "shell" not in marks:
        # The back catches the light along its line; the belly and the
        # inside of the thigh turn away.
        topline = whole & ~np.roll(whole, 1, axis=0)
        bt = np.where(topline & (cv.XX < x1 + 2), np.maximum(bt, 4 if not heavy else 3), bt)
        under = whole & ~np.roll(whole, -2, axis=0) & (cv.XX > x0 + 2)
        bt = np.where(under, np.minimum(bt, 1), bt)
        if not lying and L >= 18:
            # The shoulder blade and the haunch as their own round masses:
            # a lit rim along their upper edges, a crease in front of the thigh.
            sh_m = whole & ell(cv, x1 - L * 0.24, top + H * 0.42, L * 0.16, H * 0.42)
            hc_m = whole & ell(cv, x0 + L * 0.22, top + H * 0.4, L * 0.21, H * 0.46)
            for m_ in (sh_m, hc_m):
                rim_ = m_ & ~np.roll(m_, -1, axis=1) & (bt >= 2) & (cv.YY > top + 1)
                bt = np.where(rim_, np.maximum(bt - 1, 1), bt)
            crease = whole & (np.abs(cv.XX - (x0 + L * 0.43) + (cv.YY - top) * 0.35) < 0.6) & (cv.YY > top + H * 0.45) & (cv.YY < bottom)
            bt = np.where(crease, np.maximum(bt - 1, 1), bt)
    cv.shaded(whole, bt, coat.r, coat.out)
    if belly is not None and "shell" not in marks:
        # The pale belly follows the underside: deepest under the ribs,
        # thinning to nothing toward the elbow and the flank.
        ys_bot = np.where(body.any(axis=0), F - 1 - np.argmax(body[::-1], axis=0), -1)
        xa, xb = max(x0 + L * 0.26, hind_hip + W), x1 - L * 0.1
        xc, half = (xa + xb) / 2, max(1.0, (xb - xa) / 2)
        depth = np.clip(min(H * 0.32, 5.0) * (1 - ((np.arange(F) - xc) / half) ** 2), 0, None)
        bm = body & (ys_bot[None, :] >= 0) & (cv.YY > ys_bot[None, :] - depth[None, :])
        recolour(cv, bm, np.clip(bt, 1, 3), belly)
        if nx > 2 or ny > 6:
            throat = neck & (cv.XX > x1 - 1) & (cv.YY > hy - hh * 0.1)
            recolour(cv, throat, np.clip(bt, 1, 3), belly)
    body_marks(cv, spec, body, bt, coat, x0, x1, top, bottom, rnd)
    if furry and "shell" not in marks and "wool" not in marks:
        fur_clumps(cv, whole, coat, bt, x0, x1, top, bottom, rnd, lying)
    if mane is not None:
        crest = neck | (body & (cv.XX >= x1 - L * 0.3))
        ys_top = np.where(crest.any(axis=0), np.argmax(crest, axis=0), F)
        band = crest & (cv.YY < ys_top[None, :] + 3) & (cv.XX >= x1 - L * 0.3) & (cv.XX <= hx - 1)
        mt = np.where(cv.YY <= ys_top[None, :], 4, np.where(cv.YY == ys_top[None, :] + 1, 3, 2))
        recolour(cv, band, mt, mane)
        for x in range(int(x1 - L * 0.3), int(hx) - 1, 2):
            if ys_top[x] >= F:
                continue
            y = int(ys_top[x]) - 1
            if 0 <= y < F and cv.rgba[y, x, 3] < 200:
                cv.put(x, y, mane.r[3], mane.out)
    if "mane_ruff" in marks:
        for k in range(6):
            rx_ = x1 - L * 0.28 + k * 2
            bm_ = ell(cv, rx_, top + 1.5 + (k % 2), 3.0, 2.8)
            paint(cv, bm_, coat, bias=0.15, lo=2)
    head(cv, spec, p, hx, hy, coat, belly, horn, rnd)
    cv.outline()
    rim_light(cv)
    if spec["glow"]:
        g = spec["glow"]
        for _ in range(6):
            x, y = rnd.randrange(int(x0) + 2, int(x1) - 2), rnd.randrange(int(top) + 1, int(bottom) - 2)
            if body[y, x]:
                cv.rgba[y, x] = g
    for x, y, c in cv.posts:
        px(cv, x, y, c)
    close_edges(cv)
    return cv.image()


def body_outline(cv, spec, p, x0, x1, top, bottom, L, H, LL, W, hind_hip, hx, hy, hw, hh, lying, heavy):
    marks = spec["marks"]
    if "shell" in marks or L < 16:
        m = smooth_mask(cv, [(x0 - 0.5, (top + bottom) / 2 + 1), (x0 + L * 0.2, top + 0.5), (x0 + L * 0.6, top - 0.5),
                             (x1 + 0.5, top + H * 0.35), (x1 + 1, bottom - H * 0.25), (x1 - L * 0.2, bottom + 0.6),
                             (x0 + L * 0.25, bottom + 0.6)])
        neck = neck_mask(cv, x1, top, bottom, H, hx, hy, hw, hh, L) & ~m
        return m & (cv.YY <= GROUND + 1), neck & (cv.YY <= GROUND + 1)
    tuck = H * 0.3 if not heavy and not lying else -1.2 if heavy else 0.4
    leg_reach = 0 if lying else LL * (0.4 if not heavy else 0.26)
    pts = [
        (x0 + L * 0.08, top + H * 0.12),          # point of the rump
        (x0 + L * 0.26, top - 0.4),               # croup
        (x0 + L * 0.46, top + 0.7),               # loin, dipping
        (x1 - L * 0.36, top + 0.2),               # back
        (x1 - L * 0.20, top - 1.0),               # withers
        (x1 - L * 0.04, top + H * 0.36),          # point of the shoulder
        (x1 + 0.6, top + H * 0.62),               # brisket
        (x1 - L * 0.1, bottom + 0.6),             # behind the elbow
        (x1 - L * 0.3, bottom + 0.9),             # girth, deepest
        (x0 + L * 0.5, bottom + (-tuck * 0.55 if tuck > 0 else 1.2)),   # belly
        (x0 + L * 0.33, bottom - tuck),           # flank / tuck before the thigh
        (hind_hip + W * 0.5 + 1.8, bottom + leg_reach * 0.45),          # stifle
        (hind_hip - W * 0.5 - 1.2, bottom + leg_reach),                 # back of the gaskin top
        (x0 - 0.6, bottom - H * 0.18),            # thigh behind
        (x0 - 1.0, top + H * 0.42),               # buttock
    ]
    m = smooth_mask(cv, pts)
    if "hump" in marks:
        m |= smooth_mask(cv, [(x0 + L * 0.2, top + 2), (x0 + L * 0.3, top - 5), (x0 + L * 0.45, top - 6.5),
                              (x0 + L * 0.58, top - 4), (x0 + L * 0.66, top + 2)])
    if "wool" in marks:
        for k in range(int(x0) + 2, int(x1) - 1, 4):
            m |= ell(cv, k + 0.5, top + 1.5, 2.6, 2.4)
        for k in range(int(x0) + 4, int(x1) - 3, 5):
            m |= ell(cv, k + 0.5, bottom - 0.5, 2.6, 2.0)
        m |= ell(cv, x0 + 1.0, (top + bottom) / 2, 2.6, H / 2 - 1)
    neck = neck_mask(cv, x1, top, bottom, H, hx, hy, hw, hh, L) & ~m
    return m & (cv.YY <= GROUND + 1), neck & (cv.YY <= GROUND + 1)


def neck_mask(cv, x1, top, bottom, H, hx, hy, hw, hh, L):
    """The neck from the withers and the point of the shoulder up to the
    poll and the throat, its crest arched."""
    poll = (hx - hw * 0.32, hy - hh * 0.38)
    throat = (hx - hw * 0.05, hy + hh * 0.42)
    withers = (x1 - L * 0.24, top + 0.5)
    shoulder = (x1 - L * 0.02, top + H * 0.5)
    crest = ((withers[0] + poll[0]) / 2 - 0.5, (withers[1] + poll[1]) / 2 - 1.0)
    gullet = ((shoulder[0] + throat[0]) / 2 + 0.8, (shoulder[1] + throat[1]) / 2 + 0.6)
    return smooth_mask(cv, [withers, crest, poll, (poll[0] + hw * 0.3, poll[1] + hh * 0.3), throat, gullet, shoulder,
                            (x1 - L * 0.2, top + H * 0.55)])


def fur_clumps(cv, whole, coat, bt, x0, x1, top, bottom, rnd, lying):
    """Fur breaking the outline in pointed clumps: along the belly and the
    chest, the clumps hanging down; along the back, a few lying back."""
    ys_bot = np.where(whole.any(axis=0), F - 1 - np.argmax(whole[::-1], axis=0), -1)
    L_ = int(x1 - x0)
    if not lying:
        for x in range(int(x0) + L_ // 4, int(x1) - L_ // 6, 4):
            y = ys_bot[x]
            if y < 0 or y + 1 >= F or y >= GROUND - 1:
                continue
            for j in range(1 + (x % 2)):
                if cv.rgba[y + 1 + j, x, 3] < 200:
                    cv.put(x, y + 1 + j, coat.r[1 if j == 0 else 0], coat.out)


# ------------------------------------------------------------------ the head
def head(cv, spec, p, hx, hy, coat, belly, horn, rnd):
    marks = spec["marks"]
    hw, hh = spec["head"]
    sl, sh = spec["snout"]
    x0, y0 = hx - hw // 2, hy - hh // 2
    flick = p["ear"]
    ears = spec["ears"]
    # Ears and horns behind the head.
    if ears in ("pointy", "big_pointy", "tufted", "neat"):
        tall = {"pointy": 6, "neat": 4}.get(ears, 8)
        em = smooth_mask(cv, [(x0 + 0.5, y0 + 2.5), (x0 + 1.0 - flick * 0.5, y0 - tall * 0.5), (x0 + 2 - flick, y0 - tall),
                              (x0 + 3.6, y0 - tall * 0.4), (x0 + 5.5, y0 + 1.5)])
        et = paint(cv, em, coat, bias=0.05)
        inner = smooth_mask(cv, [(x0 + 2, y0 + 1), (x0 + 2.4 - flick, y0 - tall + 2.5), (x0 + 3.8, y0 + 0.5)]) & em
        recolour(cv, inner, np.clip(et, 1, 3), EAR_IN if ears not in ("tufted", "neat") else shifted(coat))
        if ears == "tufted":
            cv.put(x0 + 2 - flick, y0 - tall - 1, coat.r[0], coat.out)
            cv.put(x0 + 2 - flick, y0 - tall - 2, coat.r[0], coat.out)
    elif ears == "round":
        em = ell(cv, x0 + 2.5, y0 - 0.5, 2.8, 2.6)
        paint(cv, em, coat)
        tint(cv, ell(cv, x0 + 2.6, y0 - 0.1, 1.2, 1.1), coat.r[1])
    elif ears == "long":
        em = smooth_mask(cv, [(x0 + 0.5, y0 + 2), (x0 - 1.0 - flick, y0 - 6), (x0 - 1.0 - flick, y0 - 11), (x0 + 1.8 - flick, y0 - 11.5),
                              (x0 + 3.0 - flick * 0.5, y0 - 6), (x0 + 4.5, y0 + 1)])
        et = paint(cv, em, coat)
        recolour(cv, smooth_mask(cv, [(x0 + 1.2, y0), (x0 + 0.2 - flick, y0 - 9), (x0 + 1.6 - flick, y0 - 9.5), (x0 + 2.8, y0)]) & em,
                 np.clip(et, 1, 3), EAR_IN)
    elif ears in ("floppy", "side"):
        drop = 4 if ears == "floppy" else 1
        em = smooth_mask(cv, [(x0 + 1, y0 + 1), (x0 - 3.5, y0 + drop - flick), (x0 - 3.5, y0 + drop + 2.5), (x0 + 2.5, y0 + 3.5)])
        paint(cv, em, shifted(coat) if ears == "floppy" else coat)
    elif ears == "tiny":
        paint(cv, ell(cv, x0 + 2, y0 + 0.2, 1.4, 1.3), coat)
    _horns(cv, spec, x0, y0, hx, horn)
    # The head in profile.
    sx0 = x0 + hw - 3
    tip_x = sx0 + sl + 2.5
    nose_y = y0 + hh - sh
    long_snout = sl >= sh + 2
    pts = [
        (x0 + 0.2, y0 + hh * 0.55),                  # back of the skull / jaw hinge
        (x0 + hw * 0.18, y0 + 0.4),                  # poll
        (x0 + hw * 0.55, y0 - 0.2),                  # forehead
        (sx0 + (0.6 if long_snout else 0.2), y0 + hh * (0.3 if long_snout else 0.18)),  # the stop
        (tip_x - 1.2, nose_y + (0.2 if long_snout else -0.6)),   # bridge of the nose
        (tip_x + 0.6, nose_y + sh * 0.35),           # the nose
        (tip_x + 0.2, y0 + hh - 0.8),                # upper lip
        (tip_x - sl * 0.45, y0 + hh + 0.4),          # chin
        (x0 + hw * 0.45, y0 + hh + 0.3),             # under the jaw
        (x0 + hw * 0.1, y0 + hh * 0.85),             # the round of the jaw
    ]
    hm = smooth_mask(cv, pts)
    separate(cv, hm, coat.out)
    ht = volume(hm, bias=0.10, lo=1, hi=4, squash=1.1)
    # The cheek: a soft shade under the eye down to the jaw.
    cheek = hm & ell(cv, x0 + hw * 0.4, y0 + hh * 0.78, hw * 0.3, hh * 0.22)
    ht = np.where(cheek, np.maximum(np.minimum(ht, 2), 1), ht)
    cv.shaded(hm, ht, coat.r, coat.out)
    if "dark_face" in marks:
        recolour(cv, hm, ht, ramp((84, 72, 64, 255), (62, 52, 46, 255), (42, 34, 30, 255), coat.out))
    snout_mat = belly
    if "muzzle" in marks:
        snout_mat = ramp((214, 184, 140, 255), (190, 158, 116, 255), (150, 120, 84, 255), coat.out)
    elif "mask_light" in marks:
        snout_mat = ramp((246, 248, 250, 255), (228, 230, 236, 255), (184, 190, 200, 255), coat.out)
    if snout_mat is not None and "dark_face" not in marks:
        # The pale muzzle: the lips and the chin, a rounded patch at the end
        # of the face, widening down into the throat.
        mz = hm & (ell(cv, tip_x - sl * 0.45, y0 + hh - sh * 0.3, sl * 0.62 + 1.2, sh * 0.5 + 0.4)
                   | ell(cv, x0 + hw * 0.5, y0 + hh + 0.5, hw * 0.35, hh * 0.22))
        mz &= cv.YY > y0 + hh * 0.42
        recolour(cv, mz, np.clip(ht, 2, 4), snout_mat)
    if "blaze" in marks:
        bm = np.abs((cv.YY - (y0 + 1)) - (cv.XX - (x0 + hw / 2 + 1)) * ((hh - 3) / max(sl + hw / 2 - 1, 1))) < 1.1
        recolour(cv, hm & bm & (cv.YY < y0 + hh - 1), np.full(cv.XX.shape, 4), WHITE)
    if "badger_stripe" in marks:
        recolour(cv, hm & (np.abs(cv.YY - (y0 + hh * 0.45)) < 1.2) & (cv.XX < sx0 + sl), np.full(cv.XX.shape, 3), WHITE)
    if "beard" in marks:
        bd = smooth_mask(cv, [(sx0 + 0.5, y0 + hh - 0.5), (sx0 + 2.0, y0 + hh + 4.5), (sx0 + 4.5, y0 + hh - 0.5)])
        paint(cv, bd, coat, lo=1, hi=3)
    if spec["horns"] == "tusks":
        tusk = ramp((252, 246, 230, 255), (236, 226, 204, 255), (190, 176, 150, 255))
        line(cv, (tip_x - 2, y0 + hh), (tip_x, y0 + hh - 3), tusk.r[3], only_solid=False)
        cv.out[int(y0 + hh), int(tip_x - 2)] = tusk.out
    if spec["horns"] == "unicorn":
        um = smooth_mask(cv, [(hx + 0.5, y0 + 1.5), (hx + 7.5, y0 - 11), (hx + 4.5, y0 + 1.5)])
        paint(cv, um, horn, lo=2)
        for k in range(4):
            px(cv, hx + 2.6 + k * 0.9, y0 - 1 - k * 2.6, horn.r[1])
    # Nostril, mouth, eye.
    nose = NOSE_PINK if "pink_nose" in marks else darker(coat.r[0], 0.7)
    nx_, ny_ = int(tip_x), int(nose_y + sh * 0.3)
    px(cv, nx_, ny_, nose)
    px(cv, nx_ - 1, ny_, darker(coat.r[1], 0.8) if "pink_nose" not in marks else nose)
    if p["mouth"]:
        line(cv, (sx0 + 0.5, y0 + hh - 1), (tip_x - 0.5, y0 + hh - 1), (52, 24, 24, 255))
        cv.put(tip_x - 1.5, y0 + hh, (200, 80, 80, 255), (120, 40, 40, 255))
        px(cv, tip_x - 1.0, y0 + hh - 2, (246, 242, 230, 255))
    else:
        line(cv, (tip_x - 0.6 - max(2, sl * 0.55), y0 + hh - 1.2), (tip_x - 0.6, y0 + hh - 1.2), coat.r[1])
    ex, ey = int(x0 + hw * 0.55), int(y0 + hh * 0.36)
    eye = spec["eye"]
    if p["eye"] == "open":
        big = hw >= 11
        # The eye under a brow; a catch-light toward the light.
        for dx in range(2 if big else 1):
            for dy in range(2):
                px(cv, ex + dx, ey + dy, eye)
        shine = (255, 255, 255, 255) if eye[0] < 120 else _mix(eye, (255, 255, 255, 255), 0.6)
        px(cv, ex, ey, shine)
        for dx in range(-1, 2 if big else 1):
            px(cv, ex + dx, ey - 1, coat.r[1])
        px(cv, ex - 1, ey + 1, coat.r[1])
    elif p["eye"] == "shut":
        line(cv, (ex - 1, ey + 1), (ex + 1, ey + 1), coat.r[0])
    else:
        for (dx, dy) in ((-1, 0), (1, 2), (0, 1), (1, 0), (-1, 2)):
            px(cv, ex + dx, ey + dy, coat.r[0])


def _horns(cv, spec, x0, y0, hx, horn):
    horns = spec["horns"]
    if horns in ("antlers", "broad_antlers"):
        span = 9 if horns == "antlers" else 12
        w = 2.0 if horns == "antlers" else 2.6
        limb(cv, [(x0 + 4, y0 + 1), (x0 + 1.5, y0 - span * 0.6), (x0 - 3, y0 - span - 2)], w + 0.4, w * 0.6, horn)
        for k in (3, 6, 9)[: 3 if horns == "broad_antlers" else 2]:
            limb(cv, [(x0 + 3.0 - k / 3, y0 - k + 0.5), (x0 + 5 - k / 3, y0 - k - 2), (x0 + 5.5 - k / 3, y0 - k - 4)], 1.7, 1.0, horn, sep=False)
        if horns == "broad_antlers":
            pm = smooth_mask(cv, [(x0 - 2, y0 - span - 1), (x0 - 8.5, y0 - span + 0.5), (x0 - 8, y0 - span - 5), (x0 - 3, y0 - span - 4)])
            paint(cv, pm, horn)
    elif horns == "curved":
        limb(cv, [(x0 + 4, y0 + 1), (x0 + 2, y0 - 5), (x0 - 3, y0 - 6.5), (x0 - 5, y0 - 3)], 3, 1.4, horn)
    elif horns == "ram":
        rm = ell(cv, x0 + 2.5, y0 + 2.5, 4.4, 4.2)
        rt = paint(cv, rm, horn)
        ring_ = rm & ~ell(cv, x0 + 2.6, y0 + 2.8, 2.6, 2.4)
        recolour(cv, rm & ~ring_, np.clip(rt - 2, 0, 2), horn)
        for a in np.linspace(0, math.tau, 10):
            xx, yy = x0 + 2.5 + 3.4 * math.cos(a), y0 + 2.5 + 3.3 * math.sin(a)
            if (int(a * 10)) % 2 == 0 and rm[int(yy), int(xx)]:
                cv.rgba[int(yy), int(xx)] = horn.r[1]
    elif horns == "short":
        limb(cv, [(x0 + 3, y0 + 1), (x0 + 1.5, y0 - 3.5)], 2.8, 1.4, horn)
    elif horns == "straight":
        limb(cv, [(x0 + 4, y0 + 0.5), (x0 + 0.5, y0 - 11)], 2.6, 1.2, horn)
        for k in range(3):
            px(cv, x0 + 3 - k * 1.1, y0 - 2 - k * 3, horn.r[1])
    elif horns == "ox":
        limb(cv, [(x0 + 3, y0 + 0.5), (x0 - 2, y0 + 2.5), (x0 - 5, y0 - 1.5)], 3.6, 1.4, horn)
    elif horns == "crest":
        crest = one(spec["horn_col"], None, 0.7)
        for k in range(3):
            cm = smooth_mask(cv, [(x0 + k * 3, y0 + 1.5), (x0 + k * 3 + 1, y0 - 5 + k), (x0 + k * 3 + 3.5, y0 + 1.5)])
            paint(cv, cm, crest)
    elif horns == "mushrooms":
        stalk = ramp((248, 240, 226, 255), (232, 220, 200, 255), (190, 176, 150, 255))
        for (dx, h) in ((1, 7), (5, 5)):
            limb(cv, [(x0 + dx + 0.5, y0 + 0.5), (x0 + dx + 0.5, y0 - h + 0.5)], 1.6, 1.4, stalk)
            cap = ell(cv, x0 + dx + 0.5, y0 - h - 0.5, 3.2, 2.2) & (cv.YY < y0 - h + 1)
            paint(cv, cap, horn)
            cv.posts.append((int(x0 + dx - 1), int(y0 - h - 1), (255, 255, 255, 255)))


def preview(out, names, zoom=4, anim="idle"):
    """Old and new side by side for the named beasts."""
    from PIL import Image
    import generate_beasts as G
    tiles = []
    for n in names:
        spec = G.SPECIES[n]
        a = A.draw(spec, G.ANIMS[anim][0])
        b = draw(spec, G.ANIMS[anim][0])
        tiles.append((a, b))
    o = Image.new("RGBA", (len(tiles) * F, 2 * F + 4), (20, 20, 24, 255))
    for i, (a, b) in enumerate(tiles):
        for k, im in enumerate((a, b)):
            t = Image.new("RGBA", (F, F), (84, 110, 64, 255))
            t.alpha_composite(im)
            o.paste(t, (i * F, k * (F + 4)))
    o.resize((o.width * zoom, o.height * zoom), Image.NEAREST).save(out)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--preview":
        preview(args[1], args[2:] or ["grey_wolf", "bear", "deer", "cow"])
