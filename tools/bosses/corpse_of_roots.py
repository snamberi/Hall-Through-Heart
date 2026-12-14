"""The Corpse of Roots (hth-boss-design: a giant corpse worn by roots).

Something huge was buried here, and the roots grew through it until they
could stand it up. It is bloated and grey-green, hunched, its grave-shroud
rotted to rags. Its ribcage burst open long ago: roots choke the hole and
wrap a heart of glowing fungus. Half its face is bare skull with a burning
socket, the other half rotted flesh, the jaw hanging loose on roots.
Mushrooms crowd its shoulders, roots writhe up out of its back like
grasping fingers, and it swings its own gravestone, bound with roots to a
length of root as a hammer.

Moves (BossDB "corpse_of_roots"): the humanoid rows (humanoid.py).
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=27.0, shin=26.0, torso=36.0, upper=25.0, fore=25.0, hip_up=50.0, blade=72.0,
          head=(7.0, -9.0), shoulder=28.0, feet=21.0, hips=13.0, two_hand=13.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

ROT = mat("98a47e", "5a6646", "2a3020")
ROT_F = ROT.far(1)
BRUISE = mat("8a7090", "52405c", "261c2e")
BONE = mat("ece2c8", "b0a488", "6a604c")
ROOT = mat("8a6a48", "52402c", "261c12")
ROOT_F = ROOT.far(1)
SHROUD = mat("8c8270", "564e3e", "2a261c")
CAP = mat("c8603a", "86321e", "421608")
STEM = mat("eee2c4", "b2a282", "6a5c44")
STONE = mat("a2a4a0", "62645e", "2e302c")
MOSS = mat("8aac50", "527a2c", "263c16")
HOLLOW = mat("181a10", "0e100a", "060804")
FUNGUS = mat("f4ffd0", "c4f070", "6a9e28")
BLOOD = mat("5a3a1a", "3a2410", "1c1208")
HI = (244, 255, 214, 255)
MID = (196, 244, 110, 255)
DEEP = (100, 160, 40, 255)


def _back_roots(b, J, p):
    """Roots writhing up out of its back like grasping fingers."""
    n = J["neck"]
    turn = -p["fall"] * 90
    for k, (dx, ang, ln, w) in enumerate(((-24, -140, 44, 7), (-12, -112, 56, 8), (6, -84, 48, 7), (20, -58, 42, 6), (-30, -165, 30, 5))):
        pts = [(n[0] + dx, n[1] + 8)]
        a = ang + turn
        seg = ln / 4
        for i in range(4):
            a += (18 if (i + k) % 2 else -20) + math.sin(p["t"] * math.tau + k + i) * 4
            q = pts[-1]
            pts.append((q[0] + math.cos(math.radians(a)) * seg, q[1] + math.sin(math.radians(a)) * seg))
        for i in range(4):
            b.slab(pts[i], pts[i + 1], w * (1 - i * 0.2), w * (1 - (i + 1) * 0.2) + 0.6, ROOT_F, ao=1)
        tip = pts[-1]
        for s in (-1, 1):
            b.slab(tip, (tip[0] + 4 * s, tip[1] - 5), 1.6, 0.8, ROOT_F, ao=0)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    m = ROT if near else ROT_F
    out = 1 if near else -1
    b.slab(hp, kn, 22.0, 18.0, m, bias=0.05)
    b.slab(kn, (ft[0], ft[1] - 5), 16.0, 13.0, m)
    # Roots wound round the leg and into the ground.
    for f0, f1 in ((0.2, 0.5), (0.55, 0.9)):
        a, c = lerp2(hp, kn, f0), lerp2(kn, ft, f1 - 0.2)
        b.slab((a[0] - 8 * out, a[1]), (c[0] + 7 * out, c[1]), 3.2, 3.0, ROOT if near else ROOT_F, ao=1)
    b.chisel(kn, [(kn[0] - 7, kn[1]), (kn[0] - 2, kn[1] - 7), (kn[0] + 6, kn[1] - 5), (kn[0] + 7, kn[1] + 3), (kn[0], kn[1] + 6)], BONE, ao=0)
    f = ft
    b.plate([(f[0] - 10, f[1] - 8), (f[0] + 5, f[1] - 9), (f[0] + 12 * out + 1, f[1] - 3), (f[0] + 12 * out, f[1]), (f[0] - 11, f[1]),
             (f[0] - 12, f[1] - 4)], m, tone=2)
    for c in range(3):
        x = f[0] - 7 + c * 6
        b.slab((x, f[1] - 2), (x + 4 * out, f[1] + 0.5), 2.4, 1.0, ROOT, ao=0)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    bot = h[1] + 6
    body = [(n[0] - 26, n[1] + 6), (n[0] - 12, n[1] - 4), (n[0] + 14, n[1] - 4), (n[0] + 28, n[1] + 6), (h[0] + 28, h[1] - 6),
            (h[0] + 20, bot), (h[0] - 18, bot), (h[0] - 26, h[1] - 6)]
    b.plate(body, ROT, tone=3)
    b.facet([(n[0] - 26, n[1] + 6), (n[0] - 12, n[1] - 4), (n[0] - 6, bot), (h[0] - 18, bot), (h[0] - 26, h[1] - 6)], ROT, normal=(-0.6, 0.4),
            up=0.4, sep=False, ao=0)
    b.stain(h[0] - 14, h[1] - 4, 7, 9, BRUISE, seed=3, ragged=0.4)
    b.stain(n[0] + 20, n[1] + 10, 6, 7, BRUISE, seed=6, ragged=0.4)
    # The burst ribcage, choked with roots, the fungal heart inside.
    c = (n[0] + 2, n[1] + 18)
    hole = [(c[0] - 15, c[1] - 6), (c[0] - 8, c[1] - 14), (c[0] + 2, c[1] - 12), (c[0] + 12, c[1] - 14), (c[0] + 17, c[1] - 4),
            (c[0] + 14, c[1] + 8), (c[0] + 4, c[1] + 14), (c[0] - 6, c[1] + 11), (c[0] - 14, c[1] + 6)]
    b.facet(hole, BRUISE, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.16, y + (c[1] - y) * 0.16) for x, y in hole]
    b.facet(inner, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    core = p["core"]
    if core > 0.1:
        for k, (dx, dy, r) in enumerate(((-3, 0, 6.0), (4, -3, 4.5), (2, 5, 4.0))):
            q = (c[0] + dx, c[1] + dy)
            rr = r * (0.7 + 0.3 * core)
            b.chisel(q, [(q[0] - rr, q[1]), (q[0] - rr * 0.3, q[1] - rr), (q[0] + rr * 0.8, q[1] - rr * 0.4), (q[0] + rr * 0.6, q[1] + rr * 0.7),
                         (q[0] - rr * 0.3, q[1] + rr)], FUNGUS, bias=(0.4 - k * 0.15) * core, sep=False, ao=0)
        b.glow(c, MID, spill=28 * core, strength=0.45 * core)
        b.glow(c, HI)
    for k in range(4):
        y = c[1] - 10 + k * 5.5
        for s in (-1, 1):
            b.slab((c[0] + 15 * s, y - 1), (c[0] + 9 * s, y - 3), 3.0, 2.6, BONE, ao=1)
            b.slab((c[0] + 9 * s, y - 3), (c[0] + 5 * s, y + 1), 2.6, 1.8, BONE, ao=0)
    for a0, a1 in (((c[0] - 14, c[1] - 9), (c[0] + 8, c[1] + 9)), ((c[0] + 15, c[1] - 7), (c[0] - 4, c[1] + 11)),
                   ((c[0] - 4, c[1] - 13), (c[0] + 2, c[1] + 12))):
        b.slab(a0, lerp2(a0, a1, 0.5), 3.2, 2.6, ROOT, ao=1)
        b.slab(lerp2(a0, a1, 0.5), a1, 2.6, 1.6, ROOT, ao=0)
    b.streak((c[0] + 6, c[1] + 13), 12, FUNGUS.far(2), width=2)
    # The shroud's rags round its waist.
    for x, ln, w in ((-24, 20, 8), (-13, 27, 6), (0, 17, 6), (13, 25, 7), (24, 18, 6)):
        t = (h[0] + x, h[1])
        e = (t[0] + p["cape"] * 3, t[1] + ln)
        b.facet([(t[0] - w / 2, t[1]), (t[0] + w / 2, t[1]), (e[0] + w * 0.4, e[1] - 4), (e[0] + 1, e[1] + 2), (e[0] - w * 0.5, e[1] - 3)],
                SHROUD, normal=(-0.3 if x < 0 else 0.5, -0.4), up=0.7, bias=-0.1)
    b.slab((h[0] - 26, h[1]), (h[0] + 28, h[1] - 2), 4.0, 4.0, ROOT, ao=1)
    b.stain(h[0] + 6, h[1] + 22, 8, 5, BLOOD, seed=2, shift=-1)


def _shoulder(b, J, near, p):
    s0 = J["sh_n"] if near else J["sh_f"]
    o = 1 if near else -1
    m = ROT if near else ROT_F
    b.chisel((s0[0] + 2 * o, s0[1] - 2), [(s0[0] - 12 * o, s0[1] + 6), (s0[0] - 10 * o, s0[1] - 8), (s0[0] + 4 * o, s0[1] - 13),
                                         (s0[0] + 16 * o, s0[1] - 6), (s0[0] + 17 * o, s0[1] + 8), (s0[0] + 2 * o, s0[1] + 12)], m, bias=0.1)
    # Mushrooms crowding the shoulder.
    for k, (dx, h, w) in enumerate(((-6, 10, 8), (3, 15, 11), (11, 8, 7))):
        base = (s0[0] + dx * o, s0[1] - 8 + abs(dx) * 0.3)
        top = (base[0] + o * k, base[1] - h)
        b.slab(base, top, 3.0, 2.4, STEM, ao=1)
        b.facet([(top[0] - w / 2, top[1] + 2), (top[0] - w * 0.3, top[1] - 2.5), (top[0] + w * 0.3, top[1] - 3), (top[0] + w / 2, top[1] + 2)],
                CAP, normal=(-0.5, -1), up=0.6, bias=0.1)
        b.tone_line((top[0] - w / 2 + 0.5, top[1] + 2), (top[0] + w / 2 - 0.5, top[1] + 2), 1)
        b.tone_px((top[0] - 1, top[1] - 1.5), 6)
        b.tone_px((top[0] + 2, top[1] - 0.5), 6)
        if near and k == 1 and p["core"] > 0.3:
            b.glow((top[0], top[1] + 3), DEEP)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    m = ROT if near else ROT_F
    if part in ("all", "upper"):
        b.slab(sh, el, 18.0, 15.0, m)
        b.slab(lerp2(sh, el, 0.1), lerp2(sh, el, 0.9), 3.0, 3.0, ROOT if near else ROOT_F, ao=1)
    if part == "upper":
        return
    b.slab(el, hd, 14.0, 12.0, m)
    # Flesh gone from the forearm: the bones bare, roots through them.
    q0, q1 = lerp2(el, hd, 0.25), lerp2(el, hd, 0.75)
    b.slab(q0, q1, 4.0, 3.6, BONE, ao=1)
    b.slab((q0[0] + 3, q0[1] + 2), (q1[0] + 3, q1[1] + 2), 2.6, 2.4, BONE.far(1), ao=0)
    b.chisel(el, [(el[0] - 6, el[1]), (el[0] - 2, el[1] - 6), (el[0] + 6, el[1] - 3), (el[0] + 5, el[1] + 5), (el[0] - 3, el[1] + 5)], BONE, ao=0)
    f = hd
    b.plate([(f[0] - 9, f[1] - 6), (f[0] + 2, f[1] - 9), (f[0] + 10, f[1] - 3), (f[0] + 9, f[1] + 6), (f[0] - 8, f[1] + 5)], m,
            tone=3 if near else 2, bevel=1)
    for k in range(4):
        base = (f[0] - 6 + k * 4.4, f[1] + 4)
        b.slab(base, (base[0] + (k - 1.5), base[1] + 9), 2.6, 1.4, BONE, ao=0)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The jaw, hanging loose, roots holding it on.
    jy = h[1] + 6 + jaw * 4
    b.facet([(h[0] - 9, h[1] + 3), (h[0] + 12, h[1] + 2), (h[0] + 11, jy + 3), (h[0] - 8, jy + 4)], HOLLOW, normal=(1, 1), up=0, bias=-1, ao=0)
    b.plate([(h[0] - 9, jy), (h[0] + 13, jy - 1), (h[0] + 12, jy + 6), (h[0] + 3, jy + 9), (h[0] - 8, jy + 6)], BONE, tone=3, bevel=1)
    for k in range(6):
        x = h[0] - 7 + k * 3.4
        b.facet([(x, h[1] + 2.5), (x + 2, h[1] + 2.5), (x + 1, h[1] + 6)], BONE, normal=(-0.3, -1), bias=0.2, ao=0)
        b.facet([(x + 0.6, jy + 0.5), (x + 2.4, jy + 0.5), (x + 1.5, jy - 3)], BONE, normal=(-0.3, -1), ao=0)
    for s in (-9, 12):
        b.slab((h[0] + s, h[1] + 1), (h[0] + s + 1, jy + 2), 2.0, 1.4, ROOT, ao=0)
    # The skull: the near half bare bone, the far half rotted flesh.
    skull = [(h[0] - 12, h[1] + 4), (h[0] - 13, h[1] - 6), (h[0] - 7, h[1] - 14), (h[0] + 6, h[1] - 15), (h[0] + 14, h[1] - 8),
             (h[0] + 14, h[1] + 3)]
    b.plate(skull, BONE, tone=4)
    b.facet([(h[0] - 12, h[1] + 4), (h[0] - 13, h[1] - 6), (h[0] - 7, h[1] - 14), (h[0] + 1, h[1] - 15), (h[0] + 3, h[1] - 6),
             (h[0] - 1, h[1] + 4)], ROT_F, normal=(-0.4, -0.2), up=0.5, bias=0.05, sep=True, ao=0)
    b.stain(h[0] - 6, h[1] - 4, 4, 3, BRUISE, seed=4)
    b.facet([(h[0] - 8, h[1] - 3), (h[0] - 3, h[1] - 4), (h[0] - 3, h[1] - 1), (h[0] - 7, h[1] - 0.5)], HOLLOW, normal=(1, 1), up=0, bias=-1,
            sep=False, ao=0)
    b.facet([(h[0] + 3, h[1] - 7), (h[0] + 11, h[1] - 7.5), (h[0] + 11, h[1] - 1), (h[0] + 7, h[1] + 1), (h[0] + 3, h[1] - 1)], HOLLOW,
            normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.facet([(h[0] + 3, h[1] + 0.5), (h[0] + 6, h[1] + 0.5), (h[0] + 4.5, h[1] + 3)], HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    b.crack([(h[0] + 8, h[1] - 14), (h[0] + 7, h[1] - 9)])
    # Roots grown over its crown, moss on them.
    for k, (dx, ang, ln) in enumerate(((-8, -120, 14), (0, -90, 16), (9, -60, 13))):
        a = math.radians(ang)
        base = (h[0] + dx, h[1] - 12)
        tip = (base[0] + math.cos(a) * ln, base[1] + math.sin(a) * ln)
        b.slab(base, tip, 3.4, 1.4, ROOT, ao=1)
    b.facet([(h[0] - 11, h[1] - 10), (h[0] - 3, h[1] - 15), (h[0] + 2, h[1] - 13), (h[0] - 6, h[1] - 8)], MOSS, normal=(-0.5, -1), ao=0)
    H.eye(b, (h[0] + 7, h[1] - 4), p["eye"], HI, MID, DEEP, K, spill=22)


def _gravestone(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=20.0, past=14.0, floor=4.0)
    b.slab(at(-16, 0), at(L - 6, 0), 5.0, 6.0, ROOT)
    for k in (0.3, 0.6):
        b.slab(at(L * k, -3), at(L * k + 5, 3), 2.0, 2.0, ROOT.far(1), ao=0)
    # The stone: a slab with a rounded-off top cut in facets, its letters worn.
    st = [at(L - 8, -16), at(L + 6, -16), at(L + 11, -12), at(L + 14, -4), at(L + 14, 4), at(L + 11, 12), at(L + 6, 16), at(L - 8, 16)]
    b.plate(st, STONE, tone=3)
    for k in range(3):
        b.tone_line(at(L - 4 + k * 4, -9), at(L - 4 + k * 4, 9), 1)
    b.tone_line(at(L + 7, -4), at(L + 7, 4), 1)
    b.tone_line(at(L + 5, 0), at(L + 9, 0), 1)
    b.facet([at(L - 8, -16), at(L - 2, -16), at(L + 2, -7), at(L - 8, -4)], MOSS, normal=(n[0], n[1]), bias=0.1, ao=0)
    b.crack([at(L + 12, 8), at(L + 6, 10), at(L + 3, 15)])
    # Roots lashing it to the haft.
    for s in (-1, 1):
        b.slab(at(L - 8, 0), at(L + 2, 16 * s), 3.0, 2.4, ROOT, ao=1)
        b.slab(at(L - 8, 0), at(L + 2, -8 * s), 2.4, 2.0, ROOT, ao=0)
    b.stain(*at(L + 10, 6), 5, 4, BLOOD, seed=7)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 48 + p["fall"] * 20, ry=7, alpha=85)
    _back_roots(b, J, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    _shoulder(b, J, False, p)
    if raised:
        _arm(b, J, False, p)
    if p["sword_behind"]:
        _gravestone(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _head(b, J, p)
    _arm(b, J, True, p, "upper")
    _shoulder(b, J, True, p)
    if p["smear"]:
        H.smear(b, J, p, FUNGUS, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _gravestone(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, FUNGUS, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((140, 118, 86, 255), (96, 80, 58, 255), (184, 160, 120, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
for fr in ANIMS["death"]:
    fr["bx"] -= 30 * fr["fall"]
