"""What the walking, weapon-holding bosses share (hth-boss-design).

The Hollow King (hollow_king.py) is the approved template; this module
holds his machinery made general, so another humanoid boss only brings its
own proportions (Rig), materials and parts:

  Rig        leg, chest, arm and weapon lengths in design units
  pose(**kw) one frame's pose (the king's keys)
  skeleton   joints for a pose on a rig
  anims()    the king's approved animation set, row by row; each boss may
             change frames of it (it is a deep copy)
  smear, flame, dust, motes, cone, reach  shared effects and pieces in the
             boss's own colours

Moves on the sheet are always cleave, slam, cast and charge (MOVES), so
every humanoid boss plays the king's rows; BossDB "rows" maps its attacks
onto them.
"""
import copy
import math

from bosses import hollow_king as KING
from bosses import kit

SIZE = 384
G = 356
CX = 192
MOVES = KING.MOVES
ROWS = kit.rows_for(MOVES)
BUDGET = 112

pose = KING.pose
lerp = KING.lerp
lerp2 = KING.lerp2
joint = KING.joint


class Rig:
    def __init__(self, k=1.75, thigh=32.0, shin=31.0, torso=31.0, upper=21.0, fore=21.0, hip_up=61.0, blade=86.0,
                 head=(1.0, -15.0), shoulder=27.0, feet=21.0, hips=12.0, two_hand=11.0, hover=0.0):
        self.k, self.thigh, self.shin, self.torso = k, thigh, shin, torso
        self.upper, self.fore, self.hip_up, self.blade = upper, fore, hip_up, blade
        self.head, self.shoulder, self.feet, self.hips = head, shoulder, feet, hips
        self.two_hand, self.hover = two_hand, hover


def skeleton(p, R):
    kneel = p["kneel"]
    hip = (CX + p["bx"], G - R.hip_up * (1 - kneel * 0.46) + p["by"] + p["crouch"] - R.hover)
    neck = (hip[0] + p["lean"] * 0.7, hip[1] - R.torso + p["crouch"] * 0.3 + abs(p["lean"]) * 0.15)
    head = (neck[0] + R.head[0] + p["head"] * 0.8 + p["lean"] * 0.2, neck[1] + R.head[1] + p["head"] * 1.5)
    sh_n = (neck[0] + R.shoulder, neck[1] + 3)
    sh_f = (neck[0] - R.shoulder, neck[1] + 2)
    ph = p["t"] * math.tau
    stride = 11.0 * p["walk"]
    gy = G - R.hover
    fn = [hip[0] + R.feet + p["stance"] + math.sin(ph) * stride * 0.6, gy]
    ff = [hip[0] - R.feet - p["stance"] * 0.8 - math.sin(ph) * stride * 0.6, gy - 1]
    fn[1] -= max(0.0, math.cos(ph)) * 8.0 * p["walk"]
    ff[1] -= max(0.0, -math.cos(ph)) * 8.0 * p["walk"]
    hip_n = (hip[0] + R.hips, hip[1] + 2)
    hip_f = (hip[0] - R.hips, hip[1] + 1)
    kn = joint(hip_n, fn, R.thigh, R.shin, 1)
    kf = joint(hip_f, ff, R.thigh, R.shin, -1)
    if kneel:
        kn = lerp2(kn, (hip_n[0] + 12, hip_n[1] + 10), kneel)
        fn = list(lerp2(fn, (kn[0] + 3, gy), kneel))
        kf = lerp2(kf, (hip_f[0] - 5, gy - 3), kneel)
        ff = list(lerp2(ff, (hip_f[0] - 12, gy - 1), kneel))
    grip = (sh_n[0] + p["grip"][0], sh_n[1] + p["grip"][1])
    a = math.radians(p["sword"])
    d = (math.cos(a), math.sin(a))
    hn = grip
    hf = (grip[0] - d[0] * R.two_hand, grip[1] - d[1] * R.two_hand) if p["two"] else (sh_f[0] + p["far_hand"][0], sh_f[1] + p["far_hand"][1])
    en = joint(sh_n, hn, R.upper, R.fore, 1)
    ef = joint(sh_f, hf, R.upper, R.fore, -1)
    return dict(hip=hip, neck=neck, head=head, sh_n=sh_n, sh_f=sh_f, hip_n=hip_n, hip_f=hip_f, knee_n=kn, knee_f=kf,
                foot_n=tuple(fn), foot_f=tuple(ff), hand_n=hn, hand_f=hf, el_n=en, el_f=ef, grip=grip, d=d)


def fallen(L, p):
    """The joints turned for a fall (the death row), and the turn T."""
    a = -p["fall"] * math.pi / 2
    piv = (L["hip"][0], G)
    ca, sa = math.cos(a), math.sin(a)
    dx, dy = -p["fall"] * 30, -p["fall"] * 8

    def T(q):
        x, y = q[0] - piv[0], q[1] - piv[1]
        return (piv[0] + x * ca + y * sa + dx, piv[1] - x * sa + y * ca + dy)

    J = {k: (T(v) if isinstance(v, tuple) and k != "d" else v) for k, v in L.items()}
    if p["fall"]:
        ang = math.atan2(L["d"][1], L["d"][0]) - a
        J["d"] = (math.cos(ang), math.sin(ang))
    return J


def anims():
    return copy.deepcopy(KING.ANIMS)


def cone(b, base, tip, w, m):
    """A spike: two flat faces, the lit one toward the upper left."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    left, right = (base[0] + nx, base[1] + ny), (base[0] - nx, base[1] - ny)
    mid = lerp2(base, tip, 0.12)
    b.facet([left, tip, mid], m, normal=(-1, -0.4), ao=1)
    b.facet([mid, tip, right], m, normal=(1, 0.4), ao=0, sep=False)


def reach(b, g, d, longest, side=11.0, past=7.0, shortest=40, floor=None, extra=()):
    """A weapon's length, shortened only where it would leave the frame (or,
    given `floor`, sink more than that far into the ground). `extra` lists
    more (along, across) points of the head, measured from the length."""
    low = b.P((0, G + floor))[1] if floor is not None else SIZE
    pts = [(past, -side), (past, side)] + list(extra)
    for L in range(int(longest), shortest, -1):
        ok = True
        for a, s in pts:
            x, y = b.P((g[0] + d[0] * (L + a) - d[1] * s, g[1] + d[1] * (L + a) + d[0] * s))
            if x < 4 or x > SIZE - 4 or y < 4 or y > low:
                ok = False
        if ok:
            return float(L)
    return float(shortest)


def smear(b, J, p, m, hi, mid, deep, k):
    """The crescent a great swing leaves, sparks off its edge."""
    a0, a1, r0, r1 = p["smear"]
    c = (J["hip"][0] + 4, J["hip"][1] - 4)
    n = 26
    outer, inner = [], []
    for i in range(n + 1):
        t = i / n
        a = math.radians(lerp(a0, a1, t))
        w = (r1 - r0) * 0.55 * (0.08 + 0.92 * math.sin(t * math.pi * 0.85 + 0.15) ** 0.7)
        outer.append((c[0] + math.cos(a) * r1, c[1] + math.sin(a) * r1 * 0.42))
        inner.append((c[0] + math.cos(a) * (r1 - w), c[1] + math.sin(a) * (r1 - w) * 0.42))
    pts = [(x, min(y, G - 1)) for x, y in outer + inner[::-1]]
    b.facet(pts, m, normal=(-0.5, -0.8), up=0.3, bias=-0.3, sep=False, ao=0)
    md = [lerp2(o, i, 0.45) for o, i in zip(outer, inner)]
    b.facet(outer[n // 4:] + md[n // 4:][::-1], m, normal=(-0.5, -0.8), up=0.3, bias=0.2, sep=False, ao=0)
    b.tone_path(outer[n // 3:], 6)
    for i in range(9):
        t = 0.2 + i * 0.09
        a = math.radians(lerp(a0, a1, t))
        r = r1 + 3 + (i % 3) * 3
        q = (c[0] + math.cos(a) * r, c[1] + math.sin(a) * r * 0.42 - (i % 2) * 2)
        b.px(q, mid if i % 2 else hi)
        if i % 3 == 0:
            b.px((q[0] + 1 / k, q[1]), deep)


def flame(b, at, p, m, hi, mid, deep, k, tall=1.0):
    """Fire roaring up from a raised hand, sparks round it."""
    amt = p["flame"]
    base_y = at[1] - 5
    for i, (dx, hh, w) in enumerate(((-5, 14, 4.5), (0, 26, 6.5), (5, 16, 4.5), (-2, 19, 3.5), (3, 11, 3.0))):
        tip = (at[0] + dx + 1.5, base_y - hh * tall * (0.55 + 0.45 * amt))
        b.facet([(at[0] + dx - w, base_y + 2), (tip[0] - w * 0.4, lerp(base_y, tip[1], 0.55)), tip, (at[0] + dx + 0.5, base_y + 2)],
                m, normal=(-1, -0.4), bias=0.55 - i * 0.12, sep=False, ao=0)
        b.facet([(at[0] + dx + 0.5, base_y + 2), tip, (tip[0] + w * 0.3, lerp(base_y, tip[1], 0.5)), (at[0] + dx + w, base_y + 2)],
                m, normal=(1, 0), bias=0.35 - i * 0.12, sep=False, ao=0)
    b.glow((at[0] + 1, base_y - 8 * amt), hi, spill=28 * amt, strength=0.55)
    for i in range(10):
        ph = (p["t"] + i * 0.23) % 1.0
        q = (at[0] - 10 + (i * 7) % 22 + math.sin(i * 2.1) * 2, base_y - 6 - ph * 34 * amt - (i % 3) * 3)
        b.px(q, hi if i % 3 == 0 else mid)
        if i % 4 == 0:
            b.px((q[0], q[1] - 1 / k), deep)
            b.px((q[0], q[1] + 1 / k), deep)


def dust(b, p, x0, colours=((170, 156, 136, 255), (118, 106, 92, 255), (204, 192, 172, 255))):
    amt = p["dust"]
    for i in range(16):
        x = x0 + (i - 8) * 5.5 * (0.6 + amt)
        y = G - 2 - abs(math.sin(i * 1.7)) * 9 * amt
        if not 3 <= b.P((x, y))[0] <= SIZE - 4:
            continue
        b.px((x, y), colours[0] if i % 2 else colours[1])
        if i % 3 == 0:
            b.px((x + 0.6, y - 0.6), colours[2])


def motes(b, J, p, mid, deep, spread=52, rise=64):
    nk = J["neck"]
    for i in range(8):
        ph = (p["t"] + i * 0.37) % 1.0
        x = nk[0] - spread / 2 + (i * 13) % spread + math.sin(ph * 6 + i) * 2
        y = nk[1] + 30 - ph * rise
        b.px((x, y), mid if (i + int(ph * 4)) % 3 else deep)


def eye(b, at, e, hi, mid, deep, k, spill=22):
    """A burning eye: a small hot cross, a ring round it, spill."""
    if e <= 0.05:
        return
    ex, ey = at
    b.glow((ex, ey), hi if e > 0.5 else deep, spill=spill * e, strength=0.55 * e)
    ring = ((1, 0, hi), (0, 1, hi), (1, 1, hi), (-1, 0, mid), (2, 0, mid), (0, -1, mid), (1, -1, mid),
            (-1, 1, mid), (2, 1, mid), (0, 2, mid), (1, 2, mid), (-1, -1, deep), (2, -1, deep), (-1, 2, deep),
            (2, 2, deep))
    for dx, dy, col in ring:
        b.glow((ex + dx / k, ey + dy / k), col if e > 0.5 else deep)


def cape(b, J, p, m, blood, holes=True):
    """A cape from the shoulders to the ground, flaring wide at the bottom,
    torn into long points, shown either side of him (the king's cape)."""
    import numpy as np
    sf, sn, hip = J["sh_f"], J["sh_n"], J["hip"]
    sway = p["cape"]
    foot_y = G - 2 if p["fall"] < 0.5 else hip[1] + 22
    left = hip[0] - 54 - max(0.0, -sway) * 18 - p["walk"] * 3
    right = hip[0] + 50 + max(0.0, sway) * 6 - max(0.0, -sway) * 10
    lift_l = max(0.0, -sway) * 20
    tears = [2, 13, 4, 0, 15, 5, 1, 11, 3, 14, 0, 8, 4, 12, 1, 9, 2]
    hem = []
    for k, tear in enumerate(tears):
        f = k / (len(tears) - 1)
        hem.append((lerp(right, left, f), foot_y - tear - lift_l * f * f))
    pts = [(sn[0] - 6, sn[1] - 6), (sn[0] + 10, sn[1] + 6), (right - 4, lerp(sn[1], foot_y, 0.55))] + hem + \
          [(left + 4, lerp(sf[1], foot_y, 0.5) - lift_l * 0.6), (sf[0] - 12, sf[1] + 6), (sf[0] + 6, sf[1] - 6)]
    mask = b._polym([b.P(q) for q in pts])
    cx, cy = b.P((hip[0], sf[1] - 10))
    ang = np.arctan2(b.XX - cx, np.maximum(1.0, b.YY - cy))
    fold = np.floor(ang * 9.0).astype(int) % 3
    lit = np.select([fold == 0, fold == 1], [-0.1, 0.2], -0.45)
    mm = b.lay(mask, lit, m)
    if holes:
        for hx, hy, rx, ry in ((0.12, 0.8, 2.8, 3.8), (0.9, 0.72, 2.2, 3.0), (0.06, 0.6, 1.8, 2.4)):
            cxh, cyh = lerp(left, right, hx), lerp(sf[1], foot_y, hy)
            X0, Y0 = b.P((cxh, cyh))
            hole = b._polym([(X0 - b.S(rx), Y0), (X0 - b.S(rx) * 0.3, Y0 - b.S(ry)), (X0 + b.S(rx), Y0 - b.S(ry) * 0.4),
                             (X0 + b.S(rx) * 0.6, Y0 + b.S(ry)), (X0 - b.S(rx) * 0.5, Y0 + b.S(ry) * 0.8)]) & mm
            b.tone[hole] = -1
            ring = hole.copy()
            ring[1:, :] |= hole[:-1, :]
            ring[:, 1:] |= hole[:, :-1]
            ring &= ~hole & (b.tone >= 0)
            b.tone[ring] = 0
    if blood is not None:
        b.stain(lerp(left, right, 0.22), foot_y - 4, 22, 8, blood, seed=2, ragged=0.3, shift=-1)
        b.stain(lerp(left, right, 0.9), foot_y - 4, 12, 7, blood, seed=5, ragged=0.3, shift=-1)
