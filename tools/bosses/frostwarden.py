"""The Frostwarden (hth-boss-design: a hunched golem of stone and ice).

A guardian built of dark blue stone, grown over with ice. It stands bent
under its own weight, its small head sunk between two boulder shoulders
capped with snow; out of its back grow great blue crystals, taller than its
head. Its face is a block with a heavy brow over one burning ice eye, and
its stone jaw grinds open on icicle teeth. Its chest is cracked across, and
in the crack hangs a heart of glowing ice. Its arms are longer than its
legs, its fists boulders; it swings a maul of stone bound in ice, spiked.

Moves (BossDB "frostwarden"): the humanoid rows (humanoid.py).
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=24.0, shin=24.0, torso=34.0, upper=25.0, fore=25.0, hip_up=46.0, blade=70.0,
          head=(5.0, -8.0), shoulder=31.0, feet=22.0, hips=14.0, two_hand=13.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

ROCK = mat("80849a", "464a60", "202232")
ROCK_F = ROCK.far(1)
DARK = mat("5a5c70", "30324a", "16182a")
ICE = mat("e8faff", "8ed2f4", "3a7cb4")
ICE_F = ICE.far(1)
SNOW = mat("f6faff", "c6d4e8", "7a8eaa")
HOLLOW = mat("161c2c", "0e121e", "060810")
LEATHER = mat("6a4e3c", "40302a", "201814")
BLOOD = mat("6e2a3a", "441824", "220a12")
HI = (236, 250, 255, 255)
MID = (140, 210, 255, 255)
DEEP = (56, 120, 210, 255)


def _crystals(b, J, p):
    """Ice crystals growing out of its back, above the shoulders."""
    n = J["neck"]
    turn = -p["fall"] * 90
    for dx, dy, ang, ln, w in ((-30, 6, -118, 44, 11), (-18, 0, -100, 58, 13), (-6, -2, -86, 40, 9), (12, 2, -70, 50, 12),
                               (26, 6, -52, 36, 10), (-36, 14, -140, 30, 8)):
        base = (n[0] + dx, n[1] + dy)
        a = math.radians(ang + turn)
        tip = (base[0] + math.cos(a) * ln, base[1] + math.sin(a) * ln)
        d = (math.cos(a), math.sin(a))
        nn = (-d[1], d[0])
        sh = lerp2(base, tip, 0.78)
        m = ICE_F if dx < 0 else ICE
        b.facet([(base[0] + nn[0] * w / 2, base[1] + nn[1] * w / 2), (sh[0] + nn[0] * w / 2, sh[1] + nn[1] * w / 2), tip, sh, base], m,
                normal=(nn[0], nn[1]), up=0.55, bias=0.1)
        b.facet([base, sh, tip, (sh[0] - nn[0] * w / 2, sh[1] - nn[1] * w / 2), (base[0] - nn[0] * w / 2, base[1] - nn[1] * w / 2)], m,
                normal=(-nn[0], -nn[1]), up=0.55, sep=False, ao=0)
        b.tone_line(lerp2(base, tip, 0.1), lerp2(base, tip, 0.8), 6)
        if p["core"] > 0.3:
            b.glow(lerp2(base, tip, 0.45), MID)


def _leg(b, J, near):
    hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
    rk = ROCK if near else ROCK_F
    out = 1 if near else -1
    b.slab(hp, kn, 24.0, 22.0, rk, bias=0.05)
    b.slab(kn, (ft[0], ft[1] - 6), 22.0, 20.0, rk)
    k = kn
    b.plate([(k[0] - 10, k[1] - 6), (k[0], k[1] - 10), (k[0] + 10, k[1] - 6), (k[0] + 10, k[1] + 4), (k[0], k[1] + 8), (k[0] - 10, k[1] + 4)],
            rk, tone=3 if near else 2)
    cone(b, (k[0] + 6 * out, k[1] - 3), (k[0] + 14 * out, k[1] - 12), 6.0, ICE if near else ICE_F)
    b.crack([lerp2(hp, kn, 0.3), (lerp2(hp, kn, 0.5)[0] + 3, lerp2(hp, kn, 0.5)[1]), lerp2(hp, kn, 0.75)])
    f = ft
    b.plate([(f[0] - 13, f[1] - 10), (f[0] + 9, f[1] - 11), (f[0] + 14 * out + 1, f[1] - 4), (f[0] + 14 * out, f[1]), (f[0] - 13, f[1]),
             (f[0] - 15, f[1] - 5)], rk, tone=2)
    b.tone_line((f[0] - 12, f[1] - 9), (f[0] + 8, f[1] - 10), 5)
    for c in range(3):
        x = f[0] - 8 + c * 7 + (2 if near else -2)
        cone(b, (x, f[1] - 2), (x + 3 * out, f[1] + 1), 4.0, ICE if near else ICE_F)


def _torso(b, J, p):
    h, n = J["hip"], J["neck"]
    bot = h[1] + 4
    chest = [(n[0] - 30, n[1] + 6), (n[0] - 18, n[1] - 6), (n[0] + 16, n[1] - 7), (n[0] + 31, n[1] + 4), (n[0] + 28, n[1] + 20),
             (n[0] + 18, bot), (n[0] - 16, bot), (n[0] - 27, n[1] + 22)]
    b.plate(chest, ROCK, tone=2)
    b.plate([(n[0] + 2, n[1] - 7), (n[0] + 16, n[1] - 7), (n[0] + 31, n[1] + 4), (n[0] + 28, n[1] + 20), (n[0] + 18, bot), (n[0] + 2, bot)],
            ROCK, tone=3, sep=False, ao=0)
    # Big stones set in the belly, lower and darker.
    for pts in (((h[0] - 16, h[1] - 8), (h[0] - 2, h[1] - 10), (h[0] - 1, h[1] + 3), (h[0] - 15, h[1] + 4)),
                ((h[0] + 1, h[1] - 10), (h[0] + 17, h[1] - 8), (h[0] + 16, h[1] + 4), (h[0] + 1, h[1] + 3))):
        b.plate(list(pts), ROCK, tone=2, bevel=1)
    b.crack([(n[0] - 24, n[1] + 6), (n[0] - 18, n[1] + 14), (n[0] - 21, n[1] + 22)])
    b.crack([(n[0] + 22, n[1] + 2), (n[0] + 25, n[1] + 12)])
    # The cracked chest, the ice heart inside.
    c = (n[0] + 2, n[1] + 12)
    hole = [(c[0] - 13, c[1] - 2), (c[0] - 7, c[1] - 9), (c[0] - 1, c[1] - 6), (c[0] + 6, c[1] - 10), (c[0] + 13, c[1] - 3),
            (c[0] + 9, c[1] + 6), (c[0] + 2, c[1] + 10), (c[0] - 6, c[1] + 6)]
    b.facet(hole, DARK, normal=(0.4, 0.8), up=0.4, sep=False, ao=0)
    inner = [(x + (c[0] - x) * 0.2, y + (c[1] - y) * 0.2) for x, y in hole]
    b.facet(inner, HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
    core = p["core"]
    if core > 0.1:
        r = 5.0 + 2.5 * core
        b.chisel(c, [(c[0] - r, c[1]), (c[0] - r * 0.3, c[1] - r * 1.3), (c[0] + r * 0.7, c[1] - r * 0.6), (c[0] + r * 0.6, c[1] + r * 0.7),
                     (c[0] - r * 0.2, c[1] + r * 1.2)], ICE, bias=0.4 * core, sep=False, ao=0)
        b.glow(c, MID, spill=34 * core, strength=0.5 * core)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            b.glow((c[0] + dx / K, c[1] + dy / K), HI)
    # Icicles hanging from the chest's lower edge.
    for k, x in enumerate((-22, -14, -7, 9, 15, 23)):
        top = (n[0] + x, lerp(n[1] + 22, bot, 0.1 + 0.08 * (k % 2)))
        cone(b, top, (top[0] + 0.5, top[1] + 6 + (k % 3) * 3), 3.4, ICE)


def _shoulder(b, J, near, p):
    s0 = J["sh_n"] if near else J["sh_f"]
    rk = ROCK
    o = 1 if near else -1
    c = (s0[0] + 2 * o, s0[1] - 3)

    def X(dx, dy):
        return (c[0] + dx * o, c[1] + dy)

    top = [X(-16, 8), X(-14, -8), X(-2, -15), X(14, -13), X(22, -3), X(22, 10), X(10, 16), X(-10, 15)]
    if o < 0:
        top = top[::-1]
    b.plate(top, rk, tone=3 if near else 2)
    snow = [X(-14, -7), X(-2, -14), X(14, -12), X(21, -3), X(16, -1), X(6, -6), X(-4, -4), X(-12, -1)]
    if o < 0:
        snow = snow[::-1]
    b.facet(snow, SNOW, normal=(-0.3, -1), up=0.8, bias=0.15, ao=0)
    cone(b, X(8, -10), X(18, -32), 9.0, ICE if near else ICE_F)
    cone(b, X(-4, -12), X(-6, -26), 6.0, ICE if near else ICE_F)
    b.crack([X(2, 2), X(6, 8), X(4, 13)])


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    rk = ROCK if near else ROCK_F
    if part in ("all", "upper"):
        b.slab(sh, el, 20.0, 18.0, rk)
    if part == "upper":
        return
    b.slab(el, hd, 18.0, 22.0, rk)
    b.chisel(el, [(el[0] - 8, el[1] - 2), (el[0] - 2, el[1] - 9), (el[0] + 7, el[1] - 5), (el[0] + 7, el[1] + 5), (el[0] - 3, el[1] + 7)], rk,
             ao=0)
    q = lerp2(el, hd, 0.5)
    cone(b, q, (q[0] + 4 * (1 if near else -1), q[1] - 12), 5.0, ICE if near else ICE_F)
    f = hd
    b.plate([(f[0] - 11, f[1] - 8), (f[0] + 2, f[1] - 12), (f[0] + 12, f[1] - 6), (f[0] + 12, f[1] + 6), (f[0] + 1, f[1] + 11),
             (f[0] - 11, f[1] + 6)], rk, tone=3 if near else 2, bevel=2)
    for k in range(3):
        b.tone_line((f[0] - 8 + k * 6, f[1] - 9 + k * 0.6), (f[0] - 7 + k * 6, f[1] - 3), 1)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The jaw: a slab of stone hanging open on icicle teeth.
    jy = h[1] + 6 + jaw * 3
    b.facet([(h[0] - 9, h[1] + 3), (h[0] + 13, h[1] + 2), (h[0] + 13, jy + 2), (h[0] - 8, jy + 3)], HOLLOW, normal=(1, 1), up=0, bias=-1, ao=0)
    if jaw > 0.3:
        b.glow((h[0] + 3, h[1] + 4 + jaw * 1.5), MID, spill=12 * min(1.0, jaw), strength=0.35)
    b.plate([(h[0] - 10, jy), (h[0] + 14, jy - 1), (h[0] + 13, jy + 7), (h[0] + 2, jy + 10), (h[0] - 9, jy + 7)], ROCK, tone=3)
    for k in range(5):
        x = h[0] - 6 + k * 4.4
        cone(b, (x, h[1] + 3), (x + 0.3, h[1] + 7 + jaw * 1.5), 2.6, ICE)
        cone(b, (x + 2, jy + 1), (x + 2.2, jy - 3), 2.2, ICE)
    # The skull of the thing: a block with a heavy brow.
    b.plate([(h[0] - 12, h[1] + 4), (h[0] - 13, h[1] - 8), (h[0] - 6, h[1] - 14), (h[0] + 9, h[1] - 14), (h[0] + 15, h[1] - 7),
             (h[0] + 15, h[1] + 3)], ROCK, tone=3)
    b.plate([(h[0] - 13, h[1] - 6), (h[0] + 16, h[1] - 8), (h[0] + 16, h[1] - 3), (h[0] - 13, h[1] - 1)], ROCK, tone=4, bevel=1)
    b.facet([(h[0] - 14, h[1] - 9), (h[0] - 6, h[1] - 15), (h[0] + 9, h[1] - 15), (h[0] + 15, h[1] - 9), (h[0] + 6, h[1] - 11),
             (h[0] - 6, h[1] - 11)], SNOW, normal=(-0.3, -1), up=0.8, bias=0.15, ao=0)
    b.facet([(h[0] - 2, h[1] - 2), (h[0] + 12, h[1] - 3), (h[0] + 11, h[1] + 2), (h[0] - 1, h[1] + 2.5)], HOLLOW, normal=(1, 1), up=0,
            bias=-1, sep=False, ao=0)
    b.crack([(h[0] - 9, h[1] - 12), (h[0] - 6, h[1] - 6), (h[0] - 9, h[1] + 1)])
    H.eye(b, (h[0] + 6, h[1] - 0.3), p["eye"], HI, MID, DEEP, K, spill=24)
    if p["eye"] > 0.3:
        for x in range(-1, 11, 3):
            b.glow((h[0] + x, h[1] - 0.2), MID)


def _maul(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=24.0, past=18.0, floor=4.0,
                extra=((27, 0), (2, 35), (2, -35), (-14, 22), (-14, -22)))
    b.slab(at(-18, 0), at(L - 8, 0), 6.0, 6.0, DARK)
    for k in range(4):
        b.slab(at(-14 + k * 4, 0), at(-12.5 + k * 4, 0), 7.0, 7.0, LEATHER, ao=0)
    # The head: a block of stone, ice grown over it, spiked.
    head = [at(L - 11, -21), at(L + 13, -22), at(L + 16, -11), at(L + 16, 12), at(L + 12, 22), at(L - 11, 21), at(L - 14, 8), at(L - 14, -8)]
    b.plate(head, ROCK, tone=3)
    b.facet([at(L - 3, -22), at(L + 13, -22), at(L + 16, -11), at(L + 16, 5), at(L + 5, -3), at(L - 5, -11)], ICE, normal=(n[0], n[1]),
            up=0.6, bias=0.1, ao=1)
    for s in (-1, 1):
        cone(b, at(L + 1, 21 * s), at(L + 2, 33 * s), 8.0, ICE)
    cone(b, at(L + 15, 0), at(L + 26, 0), 8.0, ICE)
    for k in range(3):
        b.rivet(at(L - 10 + k * 3, 12 + k * 3))
    b.crack([at(L - 8, 8), at(L, 14), at(L + 7, 11)])
    b.glow(at(L + 5, -12), MID)
    b.glow(at(L + 5, -12), HI, spill=10, strength=0.3)
    b.stain(*at(L + 8, 14), 5, 3.5, BLOOD, seed=3)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.3)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 50 + p["fall"] * 20, ry=7, alpha=85)
    _crystals(b, J, p)
    _leg(b, J, False)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    _shoulder(b, J, False, p)
    if raised:
        _arm(b, J, False, p)
    if p["sword_behind"]:
        _maul(b, J, p)
    _leg(b, J, True)
    _torso(b, J, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _head(b, J, p)
    _arm(b, J, True, p, "upper")
    _shoulder(b, J, True, p)
    if p["smear"]:
        H.smear(b, J, p, ICE, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _maul(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, ICE, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((214, 228, 244, 255), (150, 170, 196, 255), (244, 250, 255, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
