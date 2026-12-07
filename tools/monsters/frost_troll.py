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
MANE = P.ramp("ffffff", "d4dce8", "94a0b4")
FROST = P.H("f4fbff")
LOIN = P.ramp("a08060", "6e5440", "40301e")
ICE = P.ramp("eefaff", "a8dcf4", "5a9ac8")
TUSK = P.H("f4f0e0")
EYE = P.H("bfe8ff")
SHARD = P.H("dff6ff")


def _behind(ctx):
    """The mane, running from its crown down its back."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    h, neck, hip = L["head"], L["neck"], L["hip"]
    pts = [T((h[0] - 2, h[1] - 3)), T((neck[0] - 4, neck[1] + 1)), T((hip[0] - 4.5, (neck[1] + hip[1]) / 2 + 2))]
    pic.tube(pts, 6.0, 3.6, MANE, bias=0.2)
    for k in range(3):
        q = P.lerp2(pts[1], pts[2], 0.3 + k * 0.3)
        pic.px(q[0] - 3, q[1], MANE.r[3], False)


def _torso(ctx):
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hip, neck = L["hip"], L["neck"]
    # A stooped back and a hanging pot belly.
    chest = T(((hip[0] + neck[0]) / 2 + 0.5, (hip[1] + neck[1]) / 2 - 2))
    pic.tube([T(hip), T(neck)], 9.0, 9.5, HIDE, bias=0.1)
    belly = T((hip[0] + 3.5, hip[1] - 4))
    pic.blob(belly[0], belly[1], 5.0, 5.2, HIDE, bias=0.15, sep=False)
    pic.line((belly[0] + 1, belly[1] + 1), (belly[0] + 2, belly[1] + 2), HIDE.r[1])
    # The loincloth.
    h = T(hip)
    pic.poly([(h[0] - 5, h[1] - 1.5), (h[0] + 6, h[1] - 1.5), (h[0] + 5, h[1] + 4), (h[0] + 1, h[1] + 3), (h[0] - 1, h[1] + 5), (h[0] - 5, h[1] + 3)],
             LOIN, bias=0.1)
    pic.line((h[0] - 5, h[1] - 1), (h[0] + 6, h[1] - 1), LOIN.r[0])
    _ = chest


def _head(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = T(L["head"])
    # A low heavy head thrust forward, a heavy brow, an underbite with tusks.
    pic.blob(h[0], h[1], 4.6, 4.2, HIDE, bias=0.2)
    pic.blob(h[0] + 2.8, h[1] + 2.4, 3.0, 2.2, HIDE, sep=False, lo=2)
    pic.tube([(h[0] - 2, h[1] - 2.2), (h[0] + 4.5, h[1] - 1.4)], 2.4, 2.0, HIDE, sep=False, lo=3)
    pic.blob(h[0] + 4.8, h[1] + 0.6, 1.4, 1.2, HIDE, sep=False, lo=2)
    if p["eye"] > 0.5:
        pic.glow(h[0] + 2.4, h[1] - 0.6, EYE)
    else:
        pic.line((h[0] + 1.8, h[1] - 0.6), (h[0] + 3.2, h[1] - 0.6), HIDE.r[0])
    m = p["mouth"]
    pic.line((h[0] + 1.5, h[1] + 3.2 + m), (h[0] + 5, h[1] + 3.0 + m), HIDE.r[0])
    pic.px(h[0] + 2.5, h[1] + 2.2 + m, TUSK)
    pic.px(h[0] + 2.5, h[1] + 1.4 + m, TUSK)
    pic.px(h[0] + 4.5, h[1] + 2.2 + m, TUSK)
    # Small pointed ear, frost on its crown.
    pic.poly([(h[0] - 3, h[1] - 0.5), (h[0] - 6, h[1] - 2.5), (h[0] - 2.5, h[1] + 1.5)], HIDE)
    pic.px(h[0] - 1, h[1] - 4, FROST)
    pic.px(h[0] + 1, h[1] - 4.3, FROST)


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
    pic, J = ctx["pic"], ctx["J"]
    hd = J["hand_n"] if near else J["hand_f"]
    m = HIDE if near else P.far(HIDE)
    pic.blob(hd[0], hd[1], 2.6, 2.4, m, bias=0.2)
    pic.px(hd[0] - 0.5, hd[1] - 2, FROST)
    pic.px(hd[0] + 1, hd[1] - 2, FROST)


def _near_gear_back(ctx):
    _fists(ctx, False)
    # Frost on the shoulders.
    pic, J = ctx["pic"], ctx["J"]
    s = J["sh_n"]
    pic.blob(s[0], s[1] - 0.5, 4.0, 3.2, HIDE, bias=0.25)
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
    pic.tube([ft, (ft[0] + 4, ft[1] - 0.3)], 3.2, 2.2, m)


SPEC = dict(leg=13.0, torso_len=15.0, head_r=4.2, arm=21.0, arm_w=3.8, leg_w=5.0, head_fwd=4.0, head_up=-1.5, stride=2.6, shadow=15, sh_x=2.0,
            sh_y=2.5, skin=HIDE, hand_mat=HIDE, arm_mat=HIDE, leg_mat=HIDE, torso=_torso, head_draw=_head, foot=_foot, behind=_behind,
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
