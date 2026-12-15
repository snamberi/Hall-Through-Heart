"""The frost troll: a huge, stooped troll, long-armed and pot-bellied, its
hide a pale blue-grey crusted with frost on the shoulders and knuckles, a
shaggy white mane running down its back, a heavy brow over small eyes,
tusks jutting from an underbite, a loincloth of hide, and a club that is a
single jagged block of ice. It heaves the club over its head and brings it
down in a burst of ice shards; struck, it grunts and sways; it dies
toppling forward onto its face, the club shattering. Seen as the world is
(biped.py), as big as a monster may be: one tile.
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 128
G = P.GROUND
HIDE = P.ramp("a4c0d8", "6a88ac", "3a4868")
BODY = P.ramp("8ca8c4", "5a7698", "34405e")      # the torso, a step deeper so arms and head stand off it
MANE = P.ramp("ffffff", "d4dce8", "94a0b4")
FROST = P.H("f4fbff")
LOIN = P.ramp("a08060", "6e5440", "40301e")
ICE = P.ramp("eefaff", "a8dcf4", "5a9ac8")
TUSK = P.H("f4f0e0")
EYE = P.H("bfe8ff")
SHARD = P.H("dff6ff")


def _behind(ctx):
    """The mane: a ridge of white hair from the crown down over the hump,
    lying in four locks that point back."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    h, neck = L["head"], L["neck"]
    locks = [((h[0] - 1.5, h[1] - 3.5), (h[0] - 4.5, h[1] - 5.5)), ((neck[0] - 1.5, neck[1] - 3.0), (neck[0] - 5.5, neck[1] - 4.0)),
             ((neck[0] - 4.0, neck[1] - 1.0), (neck[0] - 8.5, neck[1] + 0.5)), ((neck[0] - 5.5, neck[1] + 3.0), (neck[0] - 9.0, neck[1] + 6.0))]
    for k, (a, b) in enumerate(locks):
        pic.tube([T(a), T(P.lerp2(a, b, 0.5)), T(b)], 4.2 - k * 0.3, 1.0, MANE, bias=0.3)


def _torso(ctx):
    """One hunched mass: the rump, the long sloping back rising into a
    great hump of shoulder, the thick neck, a heavy chest and a pot belly
    hanging forward over the loincloth."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    hx, hy, nx, ny = hip[0], hip[1], neck[0], neck[1]
    pts = [(hx - 4.5, hy + 1.5), (hx - 5.5, hy - 5.0), (nx - 6.5, ny + 4.0), (nx - 3.5, ny - 2.5), (nx + 1.5, ny - 2.0),
           (nx + 5.0, ny + 2.5), (nx + 5.5, ny + 7.0), (hx + 6.5, hy - 7.0), (hx + 7.5, hy - 3.0), (hx + 5.0, hy + 0.5),
           (hx + 1.0, hy + 2.0)]
    pic.form([T(q) for q in pts], BODY, bias=0.05)
    # The fold under the chest, the round of the belly, the navel.
    pic.crease([T((hx + 1.0, hy - 2.0)), T((hx + 4.5, hy - 1.0)), T((hx + 6.5, hy - 2.5))], BODY, 1)
    # Frost crusting the hump.
    for k in range(4):
        q = T((nx - 5.0 + k * 1.8, ny - 2.0 + abs(k - 1.5) * 0.9))
        pic.px(q[0], q[1], FROST)
    # The loincloth: a hide wrapped round, its hem torn.
    pts = [(hx - 5, hy - 1.0), (hx + 6.5, hy - 0.5), (hx + 5.5, hy + 4.5), (hx + 3.5, hy + 3.0), (hx + 1.5, hy + 5.5), (hx - 0.5, hy + 3.5),
           (hx - 3.0, hy + 5.0), (hx - 5.5, hy + 2.5)]
    pic.poly([T(q) for q in pts], LOIN, bias=0.1)
    pic.line(T((hx - 5, hy - 0.5)), T((hx + 6.5, hy)), LOIN.r[0])


def _head(ctx):
    """A low heavy head thrust forward: the skull flat on top, a brow
    ridge jutting over a deep-set eye, a broad flat nose, the lower jaw
    jutting past the upper with two tusks rising from it."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = L["head"]
    m = p["mouth"]

    def Q(dx, dy):
        return T((h[0] + dx, h[1] + dy))

    # Small pointed ear, behind.
    pic.poly([Q(-2.0, -1.0), Q(-6.0, -3.0), Q(-4.5, 0.0), Q(-2.0, 1.5)], P.far(HIDE))
    pts = [(-4.0, 1.0), (-3.0, -3.0), (0.5, -4.2), (3.5, -3.6), (5.6, -2.2), (4.6, -0.6), (5.4, 0.4), (6.6, 1.6), (5.6, 2.4),
           (6.8, 3.2 + m), (6.4, 5.4 + m), (2.5, 5.6 + m), (-1.5, 4.4), (-3.6, 3.0)]
    pic.form([Q(*q) for q in pts], HIDE, bias=0.12)
    # The brow's shadow over the eye, the cheek, the line of the mouth.
    pic.line(Q(1.5, -1.4), Q(4.2, -1.4), HIDE.r[1])
    pic.crease([Q(1.0, 1.5), Q(2.5, 2.8), Q(4.0, 3.0)], HIDE, 1)
    if p["eye"] > 0.5:
        pic.px(*Q(3.4, -0.6), HIDE.r[0])
        pic.glow(*Q(3.4, -0.6), EYE)
    else:
        pic.line(Q(2.6, -0.6), Q(4.0, -0.6), HIDE.r[0])
    pic.line(Q(3.0, 3.2 + m), Q(6.6, 3.2 + m), P.H("2a3048"))
    if m > 0.4:
        pic.line(Q(3.5, 4.0 + m * 0.5), Q(6.0, 4.0 + m * 0.5), P.H("4a2838"))
    # Tusks rising from the jutting lower jaw.
    for dx, hgt in ((5.6, 2.2), (3.6, 1.6)):
        for k in range(int(hgt + 0.5)):
            pic.px(*Q(dx, 3.0 + m - k), TUSK, False)
    pic.px(*Q(5.9, 1.6), HIDE.r[0])
    for dx in (-1.0, 1.2, 3.0):
        pic.px(*Q(dx, -4.0 + abs(dx - 1) * 0.15), FROST)


def _club(ctx):
    """The club: a long jagged block of ice gripped in its near hand."""
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    if p.get("shatter"):
        return
    hd = J["hand_n"]
    ang = math.radians(p.get("swing", 60) - math.degrees(T.angle))
    d = (math.cos(ang), math.sin(ang))
    nrm = (-d[1], d[0])
    grip = (hd[0] - d[0] * 2, hd[1] - d[1] * 2)
    pic.tube([grip, (hd[0] + d[0] * 2, hd[1] + d[1] * 2)], 2.0, 2.0, ICE.__class__(ICE.r, ICE.out) if False else ICE)
    a = (hd[0] + d[0] * 2, hd[1] + d[1] * 2)
    b = (hd[0] + d[0] * 15, hd[1] + d[1] * 15)
    pts = [(a[0] + nrm[0] * 1.5, a[1] + nrm[1] * 1.5), (P.lerp(a[0], b[0], 0.5) + nrm[0] * 3.2, P.lerp(a[1], b[1], 0.5) + nrm[1] * 3.2),
           (b[0] + nrm[0] * 3.6, b[1] + nrm[1] * 3.6), (b[0] + d[0] * 1.5, b[1] + d[1] * 1.5), (b[0] - nrm[0] * 3.0, b[1] - nrm[1] * 3.0),
           (P.lerp(a[0], b[0], 0.6) - nrm[0] * 2.2, P.lerp(a[1], b[1], 0.6) - nrm[1] * 2.2), (a[0] - nrm[0] * 1.5, a[1] - nrm[1] * 1.5)]
    pic.poly(pts, ICE, bias=0.3)
    pic.line(P.lerp2(a, b, 0.3), P.lerp2(a, b, 0.9), ICE.r[4])


def _fists(ctx, near):
    """A great fist: the knuckles a ridge across the front, frosted."""
    pic, J = ctx["pic"], ctx["J"]
    hd = J["hand_n"] if near else J["hand_f"]
    m = HIDE if near else P.far(HIDE)
    pic.form([(hd[0] - 2.6, hd[1] - 1.5), (hd[0] - 0.5, hd[1] - 2.8), (hd[0] + 2.4, hd[1] - 2.0), (hd[0] + 3.0, hd[1] + 0.5),
              (hd[0] + 1.8, hd[1] + 2.6), (hd[0] - 1.5, hd[1] + 2.4), (hd[0] - 2.8, hd[1] + 0.6)], m, bias=0.15)
    pic.line((hd[0] + 2.0, hd[1] - 1.2), (hd[0] + 2.0, hd[1] + 1.6), m.r[1])
    pic.px(hd[0] + 0.5, hd[1] - 2.2, FROST)
    pic.px(hd[0] + 2.2, hd[1] - 1.6, FROST)


def _near_gear_back(ctx):
    _fists(ctx, False)
    # Frost on the shoulders.
    pic, J = ctx["pic"], ctx["J"]
    s = J["sh_n"]
    # The near shoulder: a round of muscle over the arm's root.
    pic.form([(s[0] - 3.5, s[1] + 1.0), (s[0] - 2.5, s[1] - 2.5), (s[0] + 1.0, s[1] - 3.2), (s[0] + 3.8, s[1] - 1.0),
              (s[0] + 3.0, s[1] + 2.5), (s[0] - 0.5, s[1] + 3.2)], HIDE, bias=0.25)
    for k in range(3):
        pic.px(s[0] - 2 + k * 1.6, s[1] - 3.2 + (k % 2) * 0.6, FROST)


def _near_gear(ctx):
    _fists(ctx, True)
    _club(ctx)
    p = ctx["p"]
    if p.get("burst"):
        pic, J = ctx["pic"], ctx["J"]
        x0 = J["hand_n"][0] + 10
        k = p["burst"]
        for j in range(9):
            a = math.radians(190 + j * 20)
            r = 3 + k * 10
            pic.glow(x0 + math.cos(a) * r, G - 2 + math.sin(a) * r * 0.6, SHARD if j % 2 else ICE.r[3])
    if p.get("shatter"):
        pic, J = ctx["pic"], ctx["J"]
        x0 = J["hand_n"][0]
        for j in range(8):
            pic.glow(x0 + 2 + j * 2.2, G - 1 - (j % 3), SHARD if j % 2 else ICE.r[2])


def _foot(ctx, ft, near):
    pic = ctx["pic"]
    m = HIDE if near else P.far(HIDE)
    # A broad flat foot, the heel behind the ankle, three blunt toes.
    pic.form([(ft[0] - 2.5, ft[1] - 2.5), (ft[0] + 1.5, ft[1] - 2.8), (ft[0] + 5.0, ft[1] - 1.2), (ft[0] + 5.5, ft[1] + 0.4),
              (ft[0] - 2.8, ft[1] + 0.4)], m, bias=0.1)
    for dx in (2.5, 4.0):
        pic.px(ft[0] + dx, ft[1] - 0.5, m.r[1])


SPEC = dict(leg=13.0, torso_len=15.0, head_r=4.2, arm=21.0, arm_w=3.8, leg_w=5.0, head_fwd=4.0, head_up=-1.5, stride=2.6, shadow=15, sh_x=2.0,
            sh_y=2.5, skin=HIDE, hand_mat=HIDE, arm_mat=HIDE, leg_mat=BODY, torso=_torso, head_draw=_head, foot=_foot, behind=_behind,
            near_gear_back=_near_gear_back, near_gear=_near_gear, fall_dir=1, lie=6.0)


def _anims():
    a = B.standard_anims()
    big = 1.6
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["lean"] = f.get("lean", 0) + 3.0
            f["hand"] = (f["hand"][0] * big, f["hand"][1] * big)
            f["far_hand"] = (f["far_hand"][0] * big, f["far_hand"][1] * big)
            f.setdefault("swing", 65)
            if row in ("idle", "walk", "rest", "scratch"):
                f["hand"] = (6.0, 15.0)
                f["far_hand"] = (2.0, 16.0)
                f["swing"] = 15
    a["windup"] = [B.pose(t=k / 6, lean=3 - k * 0.8, crouch=k * 0.3, hand=(4 - k * 1.6, 12 - k * 5.0), far_hand=(1 - k * 1.2, 12 - k * 4.4),
                          swing=15 - k * 36) for k in range(6)]
    a["lunge"] = [B.pose(lean=2.0, hand=(10, -8), far_hand=(6, -6), swing=-60, mouth=1),
                  B.pose(lean=5.0, crouch=2, hand=(14, 10), far_hand=(10, 10), swing=40, burst=0.3, mouth=1, bx=1),
                  B.pose(lean=5.0, crouch=2.5, hand=(14, 12), far_hand=(10, 12), swing=60, burst=0.7, bx=1),
                  B.pose(lean=4.5, crouch=2, hand=(13, 12), far_hand=(9, 12), swing=60, burst=1.0, bx=1),
                  B.pose(lean=4.0, crouch=1, hand=(9, 13), far_hand=(5, 14), swing=40), B.pose(lean=3.0, hand=(6, 15), far_hand=(2, 16), swing=15)]
    a["death"] = [B.pose(lean=1, eye=0.0, mouth=1, hand=(-2, 10), far_hand=(-4, 10), swing=30), B.pose(fall=0.15, eye=0.0, mouth=1, crouch=1, swing=40,
                  hand=(6, 12)), B.pose(fall=0.35, eye=0.0, crouch=1.5, swing=50, hand=(8, 12)), B.pose(fall=0.6, eye=0.0, crouch=1.5, swing=60, hand=(10, 10)),
                  B.pose(fall=0.85, eye=0.0, hand=(12, 6), shatter=1), B.pose(fall=1.0, eye=0.0, hand=(14, 4), shatter=1),
                  B.pose(fall=1.0, eye=0.0, by=0.3, hand=(14, 4), shatter=1), B.pose(fall=1.0, eye=0.0, by=0.3, hand=(14, 4), shatter=1)]
    return a


ANIMS = _anims()


def draw(p):
    return P.pad(B.draw(SPEC, p), SIZE)
