"""The Pale Matron (hth-boss-design: a floating widow-wraith).

The mother of the dead houses, floating a hand above the ground in her
funeral gown. Her face is porcelain, cracked across, black tears run from
both eyes; one eye burns violet, and her mouth is stitched until she
screams, when it tears open into a long gape of needle teeth. A crown of
black candles and thorns holds a torn veil that hangs to her waist behind
her. Her bodice is laced over bone stays. Her skirt is a cage of ribs, and
in it the souls she keeps press their faces to the bars, glowing violet;
the gown hangs in tatters round the cage and trails off into nothing
above the ground. Her arms are too long, her fingers end in hooks, and she
reaps with a scythe of black wood and pale steel.

Moves (BossDB "pale_matron"): the humanoid rows (humanoid.py): cleave
(the scythe reaped round), slam, cast (violet fire raised: her children
rise), charge (she glides at you).
"""
import math

from bosses import humanoid as H
from bosses import paint as B
from bosses.paint import mat

SIZE, G, CX = H.SIZE, H.G, H.CX
MOVES, ROWS, BUDGET = H.MOVES, H.ROWS, H.BUDGET
R = H.Rig(k=1.75, thigh=28.0, shin=27.0, torso=32.0, upper=25.0, fore=25.0, hip_up=58.0, blade=74.0,
          head=(2.0, -14.0), shoulder=18.0, feet=10.0, hips=7.0, two_hand=14.0, hover=12.0)
K = R.k
lerp, lerp2, pose, cone = H.lerp, H.lerp2, H.pose, H.cone

GOWN = mat("6e5c84", "3c2e52", "1a1428")
GOWN_F = GOWN.far(1)
LACE = mat("bab2ca", "7a7092", "3c3652")
PALE = mat("f2eef4", "bab2c6", "6e6682")
BONE = mat("e8e0d0", "aca090", "665c50")
FLESH = mat("b6a8bc", "6e6278", "342c3e")
CANDLE = mat("3e3842", "221e26", "0e0c10")
WOOD = mat("4a3e44", "2a2228", "141014")
STEEL = mat("d6d4e2", "8c88a0", "443f58")
HOLLOW = mat("1c1424", "120c18", "08060c")
HAIR = mat("54466a", "2e2440", "16101e")
SOUL_M = mat("f4eaff", "b884ff", "6a34c8")
BLOOD = mat("6a1830", "420c1e", "20060e")
HI = (244, 232, 255, 255)
MID = (186, 132, 255, 255)
DEEP = (108, 58, 204, 255)


def _veil(b, J, p):
    """The torn veil behind her, from the crown down past her waist."""
    h, hip = J["head"], J["hip"]
    sw = p["cape"] * 6
    top = h[1] - 14
    bot = hip[1] + 18
    tears = [0, 9, 2, 14, 4, 0, 11, 3, 8, 1]
    hem = []
    for i, t in enumerate(tears):
        f = i / (len(tears) - 1)
        hem.append((lerp(h[0] + 30 + sw * 0.4, h[0] - 40 - sw, f), bot - t - f * 8))
    pts = [(h[0] - 12, top), (h[0] + 14, top), (h[0] + 26, h[1] + 10)] + hem + [(h[0] - 34, h[1] + 12)]
    b.facet(pts, LACE.far(2), normal=(-0.3, -0.5), up=0.6, bias=-0.15)
    for x0, x1 in ((-8, -30), (0, -12), (8, 6), (14, 22)):
        b.tone_line((h[0] + x0, top + 6), (h[0] + x1 - sw * 0.5, bot - 14), 1)
    for i in range(14):
        q = (h[0] - 30 + (i * 7) % 56, h[1] + 8 + (i * 13) % 30)
        b.tone_px(q, 5)


def _gown(b, J, p):
    """The skirt: a cage of ribs, souls behind the bars, the gown in
    tatters round it, trailing off above the ground."""
    h = J["hip"]
    sw = p["cape"] * 4 + math.sin(p["t"] * math.tau) * 2
    low = G - 8 if p["fall"] < 0.5 else min(G - 4, h[1] + 24)
    # The gown's back half, behind the cage.
    back = [(h[0] - 18, h[1] - 6), (h[0] + 18, h[1] - 6), (h[0] + 38 + sw, low - 10)]
    tears = [0, 8, 3, 12, 1, 7, 0, 10, 4, 0]
    for i, t in enumerate(tears):
        f = i / (len(tears) - 1)
        back.append((lerp(h[0] + 36 + sw, h[0] - 40 + sw, f), low - t + abs(f - 0.5) * -6))
    back.append((h[0] - 40 + sw, low - 12))
    b.facet(back, GOWN_F, normal=(-0.3, -0.5), up=0.7, bias=-0.1)
    # The souls inside: faces pressed to the bars.
    core = p["core"]
    for k, (dx, dy, s) in enumerate(((-16, 26, 1.0), (4, 20, 1.15), (20, 30, 0.95), (-4, 38, 0.9))):
        c = (h[0] + dx + sw * 0.4, h[1] + dy)
        face = [(c[0] - 5 * s, c[1] - 3 * s), (c[0] - 2 * s, c[1] - 7 * s), (c[0] + 3 * s, c[1] - 6 * s), (c[0] + 5 * s, c[1] - 1 * s),
                (c[0] + 3 * s, c[1] + 7 * s), (c[0] - 3 * s, c[1] + 7 * s)]
        b.facet(face, SOUL_M if core > 0.2 else GOWN_F, normal=(-0.4, -0.6), up=0.5, bias=-0.1 * core - 0.3, sep=False, ao=0)
        for ex in (-2, 1.8):
            b.tone_px((c[0] + ex * s, c[1] - 1.5 * s), 1)
        b.facet([(c[0] - 1.2 * s, c[1] + 1.5 * s), (c[0] + 1.2 * s, c[1] + 1.5 * s), (c[0] + 0.8 * s, c[1] + 4.5 * s), (c[0] - 0.8 * s, c[1] + 4.5 * s)],
                HOLLOW, normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
        if core > 0.2:
            b.glow((c[0], c[1]), MID, spill=12 * core, strength=0.3 * core)
    # The ribs of the cage, curving out and back in.
    for k in range(7):
        f = k / 6
        x0 = lerp(h[0] - 14, h[0] + 14, f)
        x1 = lerp(h[0] - 34, h[0] + 34, f) + sw
        x2 = lerp(h[0] - 26, h[0] + 26, f) + sw
        top, mid, bot = (x0, h[1] - 2), (x1, h[1] + 24), (x2, low - 14)
        m = BONE if f > 0.35 else BONE.far(1)
        b.slab(top, mid, 3.4, 3.0, m, ao=1)
        b.slab(mid, bot, 3.0, 2.2, m, ao=0)
    for y, wd in ((h[1] + 14, 30), (h[1] + 34, 32)):
        b.slab((h[0] - wd + sw * 0.6, y), (h[0] + wd + sw * 0.6, y - 1), 2.2, 2.2, BONE.far(1), ao=0)
    # Tatters of the gown hanging over the cage in front.
    for x, ln, w in ((-30, 44, 8), (-12, 30, 6), (24, 40, 9), (34, 30, 6)):
        t = (h[0] + x * 0.6, h[1] - 2)
        e = (h[0] + x + sw, h[1] + ln)
        pts = [(t[0] - w * 0.4, t[1]), (t[0] + w * 0.4, t[1]), (e[0] + w * 0.5, e[1] - 4), (e[0] + 1, e[1] + 3), (e[0] - w * 0.5, e[1] - 2)]
        b.facet(pts, GOWN, normal=(-0.2 if x < 0 else 0.6, -0.4), up=0.7)
    b.stain(h[0] - 8, h[1] + 4, 6, 3, BLOOD, seed=3)


def _bodice(b, J, p):
    h, n = J["hip"], J["neck"]
    pts = [(n[0] - 14, n[1] + 2), (n[0] - 6, n[1] - 3), (n[0] + 8, n[1] - 3), (n[0] + 15, n[1] + 2), (n[0] + 11, n[1] + 16),
           (h[0] + 9, h[1] - 2), (h[0] + 1, h[1] + 4), (h[0] - 8, h[1] - 2), (n[0] - 11, n[1] + 16)]
    b.plate(pts, GOWN, tone=3)
    # Bone stays and the lacing.
    for x in (-8, -3, 5, 10):
        b.slab((n[0] + x, n[1] + 3), (lerp(n[0], h[0], 0.9) + x * 0.7, h[1] - 3), 1.6, 1.4, BONE, ao=0)
    for k in range(6):
        y = n[1] + 5 + k * 4
        b.slab((n[0] - 0.5, y), (n[0] + 3.5, y + 2), 1.0, 1.0, LACE, ao=0, sep=False)
        b.slab((n[0] + 3.5, y), (n[0] - 0.5, y + 2), 1.0, 1.0, LACE, ao=0, sep=False)
    # A high collar of lace, spiked.
    for i in range(7):
        a = math.radians(-160 + i * 23)
        base = (n[0] + 1 + math.cos(a) * 9, n[1] + 2 + math.sin(a) * 4)
        cone(b, base, (base[0] + math.cos(a) * 9, base[1] + math.sin(a) * 9 - 4), 4.2, LACE)
    b.facet([(n[0] - 12, n[1] + 1), (n[0] + 14, n[1] + 1), (n[0] + 11, n[1] + 6), (n[0] - 9, n[1] + 6)], LACE, normal=(-0.3, -0.8), bias=0.1)
    b.streak((n[0] + 9, n[1] + 8), 12, BLOOD, width=2)


def _arm(b, J, near, p, part="all"):
    sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
    gw = GOWN if near else GOWN_F
    fl = FLESH if near else FLESH.far(1)
    if part in ("all", "upper"):
        b.slab(sh, el, 10.0, 7.0, gw)
        b.facet([(sh[0] - 7, sh[1] - 4), (sh[0] + 7, sh[1] - 5), (sh[0] + 9, sh[1] + 5), (sh[0] - 8, sh[1] + 6)], gw, normal=(-0.4, -0.8),
                bias=0.1)
    if part == "upper":
        return
    cuff = lerp2(el, hd, 0.35)
    b.slab(el, cuff, 7.0, 13.0, LACE if near else LACE.far(1))
    b.slab(cuff, hd, 5.0, 4.0, fl)
    b.chisel(el, [(el[0] - 3, el[1] - 2), (el[0], el[1] - 3.5), (el[0] + 3, el[1] - 1), (el[0] + 2, el[1] + 3), (el[0] - 2, el[1] + 3)], gw, ao=0)
    f = hd
    b.plate([(f[0] - 4, f[1] - 4), (f[0] + 3, f[1] - 5), (f[0] + 5, f[1] + 2), (f[0] - 4, f[1] + 4)], fl, tone=3, bevel=1)
    if not (near or p["two"]) or (not near and p["flame"]):
        for k in range(4):
            x = f[0] - 3 + k * 2.6
            b.facet([(x - 0.9, f[1] + 2.5), (x + 0.9, f[1] + 2.5), (x + 3.5, f[1] + 13), (x + 0.4, f[1] + 9)], BONE, normal=(-0.6, -0.5), ao=0)


def _head(b, J, p):
    h = J["head"]
    jaw = p["jaw"]
    # The crown: black candles and thorns.
    for dx, tall, kind in ((-10, 9, 1), (-6, 13, 0), (-1, 8, 1), (3, 16, 0), (8, 9, 1), (11, 12, 0)):
        base = (h[0] + dx, h[1] - 11)
        if kind == 1:
            cone(b, base, (base[0] + dx * 0.25, base[1] - tall), 3.4, CANDLE)
        else:
            b.plate([(base[0] - 1.8, base[1] - tall), (base[0] + 1.8, base[1] - tall), (base[0] + 1.8, base[1]), (base[0] - 1.8, base[1])], CANDLE,
                    tone=3, bevel=1, ao=1)
            tip = (base[0] + 0.4, base[1] - tall - 6)
            b.facet([(base[0] - 1.5, base[1] - tall - 0.5), tip, (base[0] + 1.5, base[1] - tall - 0.5)], SOUL_M, normal=(-0.3, -1), bias=0.5,
                    ao=0, sep=False)
            b.glow((base[0], base[1] - tall - 2), MID, spill=6, strength=0.3)
    b.plate([(h[0] - 12, h[1] - 13), (h[0] + 13, h[1] - 13), (h[0] + 12, h[1] - 9), (h[0] - 11, h[1] - 9)], CANDLE, tone=3, bevel=1)
    # The hair, black and long, framing the face.
    b.facet([(h[0] - 12, h[1] - 10), (h[0] + 12, h[1] - 10), (h[0] + 14, h[1] + 4), (h[0] + 11, h[1] + 20), (h[0] + 6, h[1] + 10),
             (h[0] - 8, h[1] + 12), (h[0] - 13, h[1] + 22), (h[0] - 15, h[1] + 4)], HAIR, normal=(-0.4, -0.6), up=0.5, bias=-0.1)
    # The porcelain face, a long oval cut in planes.
    face = [(h[0] - 8, h[1] - 3), (h[0] - 6, h[1] - 9), (h[0] + 1, h[1] - 11), (h[0] + 8, h[1] - 8), (h[0] + 10, h[1] - 1),
            (h[0] + 8, h[1] + 8), (h[0] + 3, h[1] + 14), (h[0] - 2, h[1] + 13), (h[0] - 7, h[1] + 6)]
    b.plate(face, PALE, tone=4)
    b.facet([(h[0] - 8, h[1] - 3), (h[0] - 6, h[1] - 9), (h[0] - 1, h[1] - 10.5), (h[0] - 2, h[1] + 13), (h[0] - 7, h[1] + 6)], PALE,
            normal=(-0.5, 0.5), up=0.3, sep=False, ao=0)
    b.tone_line((h[0] + 2, h[1] - 10), (h[0] + 2.5, h[1] + 2), 6)
    # Eyes: dark hollows, tears running down; the near one burns.
    for ex, w in ((-4, 2.6), (5.5, 3.2)):
        b.facet([(h[0] + ex - w, h[1] - 3), (h[0] + ex, h[1] - 5.5), (h[0] + ex + w, h[1] - 3), (h[0] + ex, h[1] - 0.5)], HOLLOW,
                normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
        b.slab((h[0] + ex - 0.5, h[1] - 0.5), (h[0] + ex - 1, h[1] + 9 + (ex > 0) * 3), 1.2, 0.8, HOLLOW, ao=0, sep=False)
    b.crack([(h[0] + 9, h[1] - 6), (h[0] + 5, h[1] - 1), (h[0] + 7, h[1] + 4), (h[0] + 3, h[1] + 9)])
    b.crack([(h[0] - 6, h[1] - 8), (h[0] - 3, h[1] - 5)])
    # The mouth: stitched shut, torn wide open when she screams.
    my = h[1] + 6
    if jaw < 0.8:
        b.tone_line((h[0] - 1.5, my), (h[0] + 5.5, my - 0.3), 1)
        for k in range(4):
            x = h[0] - 0.5 + k * 1.8
            b.tone_line((x, my - 1.2), (x, my + 1.2), 0)
    else:
        g = (jaw - 0.6) * 4.0
        b.facet([(h[0] - 1.5, my - 1), (h[0] + 5.5, my - 1.5), (h[0] + 4.5, my + g), (h[0] + 2, my + g + 3), (h[0] - 0.5, my + g)], HOLLOW,
                normal=(1, 1), up=0, bias=-1, sep=False, ao=0)
        for k in range(4):
            x = h[0] - 0.5 + k * 1.6
            b.facet([(x, my - 0.8), (x + 0.9, my - 0.8), (x + 0.45, my + 2.4)], BONE, normal=(-0.3, -1), bias=0.3, ao=0)
            b.facet([(x, my + g + 0.5), (x + 0.9, my + g + 0.5), (x + 0.45, my + g - 2)], BONE, normal=(-0.3, -1), bias=0.1, ao=0)
        b.glow((h[0] + 2, my + g * 0.5), DEEP)
    H.eye(b, (h[0] + 5.2, h[1] - 3.2), p["eye"], HI, MID, DEEP, K, spill=24)


def _scythe(b, J, p):
    g, d = J["grip"], J["d"]
    n = (-d[1], d[0])

    def at(k, s=0.0):
        return (g[0] + d[0] * k + n[0] * s, g[1] + d[1] * k + n[1] * s)

    L = H.reach(b, g, d, R.blade, side=40.0, past=6.0)
    b.slab(at(-24, 0), at(L + 4, 0), 3.6, 3.2, WOOD)
    b.tone_line(at(-22, -1.2), at(L, -1.0), 4)
    for k in (-18, 10):
        b.slab(at(k, 0), at(k + 2.5, 0), 4.6, 4.6, BONE, ao=0)
    # The blade: a long curved hook swept back from the end of the snath.
    pts_o, pts_i = [], []
    for i in range(9):
        f = i / 8
        a = f * 1.25
        r = 40
        x = L + 2 - math.sin(a) * r * 0.55 - f * 8
        s = -(1 - math.cos(a)) * r * 0.2 - f * 40
        pts_o.append(at(x, s))
        w = 10.0 * (1 - f) ** 0.8 + 0.4
        pts_i.append(at(x - w * 0.9, s + w * 0.35))
    b.facet(pts_o + pts_i[::-1], STEEL, normal=(n[0], n[1]), up=0.6)
    b.tone_path(pts_o, 6)
    b.facet(pts_i[:6] + [lerp2(o, i, 0.4) for o, i in zip(pts_o[:6], pts_i[:6])][::-1], STEEL, normal=(-n[0], -n[1]), up=0.4, sep=False, ao=0)
    for i in range(1, 7, 2):
        b.glow(lerp2(pts_o[i], pts_i[i], 0.5), MID if i != 3 else HI)
    b.stain(*lerp2(pts_o[2], pts_i[2], 0.5), 3.5, 2, BLOOD, seed=2)
    b.plate([at(L - 2, -4), at(L + 6, -4), at(L + 6, 4), at(L - 2, 4)], CANDLE, tone=3, bevel=1)
    # A skull-less bone charm swinging under the head.
    q = at(L + 2, 6)
    b.slab(q, (q[0], q[1] + 9), 1.0, 1.0, LACE, ao=0, sep=False)
    b.slab((q[0], q[1] + 9), (q[0] + 0.3, q[1] + 14), 2.4, 1.8, BONE, ao=0)


def draw(p):
    b = B.Boss(SIZE, G, K, CX, G)
    b.rim = (DEEP, 0.35)
    J = H.fallen(H.skeleton(p, R), p)
    b.shadow(J["hip"][0] + p["fall"] * 24, 34 + p["fall"] * 20, ry=6, alpha=70)
    _veil(b, J, p)
    raised = J["hand_f"][1] < J["sh_f"][1] - 6 and not p["two"]
    if not raised:
        _arm(b, J, False, p, "upper" if p["two"] else "all")
    if p["sword_behind"]:
        _scythe(b, J, p)
    _gown(b, J, p)
    _bodice(b, J, p)
    if raised:
        _arm(b, J, False, p)
    if p["two"]:
        _arm(b, J, False, p, "lower")
    _arm(b, J, True, p, "upper")
    _head(b, J, p)
    if p["smear"]:
        H.smear(b, J, p, SOUL_M, HI, MID, DEEP, K)
    if not p["sword_behind"]:
        _scythe(b, J, p)
    _arm(b, J, True, p, "lower")
    if p["flame"]:
        H.flame(b, J["hand_f"], p, SOUL_M, HI, MID, DEEP, K)
    if p["dust"]:
        H.dust(b, p, J["grip"][0] + J["d"][0] * R.blade * 0.9, ((150, 120, 190, 255), (96, 74, 130, 255), (210, 190, 240, 255)))
    if p["motes"]:
        H.motes(b, J, p, MID, DEEP)
    return b.finish()


ANIMS = H.anims()
# She floats: no kneeling on the ground in her entrance; she hangs limp
# in the air and lifts her head instead.
for fr in ANIMS["intro"] + ANIMS["death"]:
    if fr["kneel"]:
        fr["crouch"] += fr["kneel"] * 10
        fr["kneel"] = 0.0
# Parts laid out sideways from the body (arms, veil, skirt) reach past the
# frame as the body tips over: it falls from further left.
for fr in ANIMS["death"]:
    fr["bx"] -= 34 * fr["fall"]
