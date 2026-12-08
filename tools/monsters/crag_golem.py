"""The crag golem: a hulk of fitted boulders, a broad cracked chest and a
small head sunk between massive shoulders, arms of stacked stones ending in
fists the size of its head, short pillar legs. Moss and small ferns grow
in its joints, and an amber light glows through the seams between its
stones, brightest in the chest. It raises both fists high and brings them
down in a slam that cracks the ground; struck, chips fly; it dies coming
apart, its stones tumbling into a heap with the light going out.
Seen as the world is (biped.py), as big as a monster may be: one tile.
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 128
G = P.GROUND
STONE = P.ramp("b4aa98", "7a7064", "443e3a")
DARK = P.ramp("8e8478", "5e5650", "34302e")
MOSS = P.ramp("a8c060", "6e8a38", "3e5222")
GLOW = P.H("ffc050")
GLOW2 = P.H("ff8a2a")
DIM = P.H("6a4a2a")
CHIP = P.H("8a8070")


def _lit(p):
    return p.get("light", 1.0)


def _seam(pic, a, b, p):
    """A glowing seam between two stones."""
    c = GLOW if _lit(p) > 0.6 else GLOW2 if _lit(p) > 0.2 else DIM
    pic.line(a, b, c)


def _torso(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    hip, neck = L["hip"], L["neck"]
    # Hips: a wide flat stone; chest: a great boulder above it.
    h = T((hip[0], hip[1] - 1))
    pic.blob(h[0], h[1], 6.5, 3.6, DARK, bias=0.1)
    c = T(((hip[0] + neck[0]) / 2 + 1, (hip[1] + neck[1]) / 2 - 1))
    pic.blob(c[0], c[1], 8.6, 8.0, STONE, bias=0.15)
    # The cracks across the chest, the light brightest where they meet.
    _seam(pic, (c[0] - 4, c[1] - 4), (c[0] + 1, c[1] - 0.5), p)
    _seam(pic, (c[0] + 1, c[1] - 0.5), (c[0] + 5, c[1] - 3), p)
    _seam(pic, (c[0] + 1, c[1] - 0.5), (c[0] + 0, c[1] + 5), p)
    _seam(pic, (c[0] - 6, c[1] + 6), (c[0] + 6, c[1] + 6.5), p)
    if _lit(p) > 0.3:
        pic.glow(c[0] + 1, c[1] - 0.5, (255, 240, 200, 255))
        pic.glow(c[0] + 2, c[1] - 0.5, GLOW)
    # Moss on the top of the chest.
    pic.blob(c[0] - 3, c[1] - 7, 3.0, 1.3, MOSS, sep=False, lo=2)


def _head(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    h = T(L["head"])
    pic.blob(h[0], h[1] + 1.5, 3.4, 3.0, STONE, bias=0.2)
    pic.line((h[0] - 0.5, h[1] + 0.2), (h[0] + 3, h[1] + 0.6), DARK.r[0])
    if p["eye"] > 0.5 and _lit(p) > 0.3:
        pic.glow(h[0] + 1.0, h[1] + 1.2, GLOW)
        pic.glow(h[0] + 2.6, h[1] + 1.4, GLOW)
    # A fern sprouting from its crown.
    pic.line((h[0] - 1, h[1] - 1.5), (h[0] - 2.5, h[1] - 4), MOSS.r[2], False)
    pic.px(h[0] - 3, h[1] - 3.5, MOSS.r[3], False)
    pic.px(h[0] - 1.5, h[1] - 3.5, MOSS.r[3], False)


def _shoulder(ctx, near):
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    s = J["sh_n"] if near else J["sh_f"]
    m = STONE if near else P.far(STONE)
    pic.blob(s[0], s[1] - 0.5, 4.6, 4.0, m, bias=0.2)
    if near:
        pic.blob(s[0] - 1.5, s[1] - 4.0, 2.2, 0.9, MOSS, sep=False, lo=2)


def _fist(ctx, near):
    pic, J, p = ctx["pic"], ctx["J"], ctx["p"]
    el, hd = (J["el_n"], J["hand_n"]) if near else (J["el_f"], J["hand_f"])
    m = STONE if near else P.far(STONE)
    # A stone at the elbow, and the fist: as big as its head.
    pic.blob(el[0], el[1], 3.0, 2.8, m, bias=0.15)
    pic.blob(hd[0], hd[1], 4.0, 3.6, m, bias=0.25)
    pic.line((hd[0] - 1, hd[1] - 2), (hd[0] - 1, hd[1] + 2), (m.r[1]))
    if near:
        _seam(pic, (el[0] - 1.5, el[1] + 2.5), (el[0] + 1.5, el[1] + 2.8), p)


def _far_gear(ctx):
    _shoulder(ctx, False)


def _behind(ctx):
    pass


def _near_gear_back(ctx):
    _fist(ctx, False)
    _shoulder(ctx, True)


def _near_gear(ctx):
    _fist(ctx, True)
    p = ctx["p"]
    if p.get("crack"):
        # The ground cracking where the fists came down, chips flying.
        pic, J = ctx["pic"], ctx["J"]
        x0 = J["hand_n"][0]
        k = p["crack"]
        for j in range(6):
            a = math.radians(200 + j * 28)
            r = 4 + k * 8
            pic.glow(x0 + math.cos(a) * r, G - 2 + math.sin(a) * r * 0.5 - k * 2, CHIP if j % 2 else STONE.r[3])
        pic.line((x0 - 6, G - 0.5), (x0 + 7, G - 0.5), DARK.r[0])
    if p.get("chips"):
        pic, J = ctx["pic"], ctx["J"]
        n = J["neck"]
        for j in range(5):
            pic.glow(n[0] + 7 + j * 1.6, n[1] + 2 - j * 1.5 + (j % 2) * 2, CHIP)


def _foot(ctx, ft, near):
    pic = ctx["pic"]
    m = DARK if near else P.far(DARK)
    pic.blob(ft[0] + 1, ft[1] - 1.5, 3.6, 2.0, m, bias=0.1)


SPEC = dict(leg=13.0, torso_len=15.0, head_r=3.2, arm=17.0, arm_w=4.6, leg_w=5.4, head_fwd=2.0, head_up=-3.0, stride=2.4, shadow=15, sh_x=3.0,
            sh_y=1.0, skin=STONE, hand_mat=STONE, arm_mat=P.far(STONE, 0), leg_mat=DARK, torso=_torso, head_draw=_head, foot=_foot,
            behind=_behind, far_gear=_far_gear, near_gear_back=_near_gear_back, near_gear=_near_gear, fall_dir=-1, lie=6.0)


def _heap(p):
    """Come apart: its stones tumbled into a heap, the light dying."""
    pic = P.Pic()
    k = p["heap"]
    pic.shadow(46, 16, alpha=70)
    stones = [(-11, 2.8, 4.2), (-5, 4.0, 5.0), (2, 3.5, 5.6), (9, 2.6, 4.0), (-2, 8.0, 4.6), (5, 7.0, 3.6), (14, 1.6, 2.6), (-15, 1.4, 2.4)]
    for j, (dx, h, r) in enumerate(stones):
        fall = min(1.0, k * 1.6 - j * 0.06)
        y = G - h - (1 - max(0.0, fall)) * (10 + j * 2)
        x = 46 + dx * (0.7 + 0.3 * max(0.0, fall))
        pic.blob(x, y, r, r * 0.85, STONE if j % 3 else DARK, bias=0.2)
    pic.blob(40, G - 9.5, 2.0, 0.9, MOSS, sep=False, lo=2)
    light = max(0.0, 1 - k * 1.3)
    if light > 0.05:
        pic.glow(47, G - 6, GLOW if light > 0.5 else GLOW2)
        pic.glow(48, G - 6, GLOW2 if light > 0.5 else DIM)
    return pic.finish()


def _anims():
    a = B.standard_anims()
    big = 1.5
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["hand"] = (f["hand"][0] * big, f["hand"][1] * big)
            f["far_hand"] = (f["far_hand"][0] * big, f["far_hand"][1] * big)
            if row in ("idle", "walk", "rest", "scratch"):
                f["hand"] = (6.0, 13.0)
                f["far_hand"] = (3.0, 13.5)
    # Both fists raised high, then brought down together.
    a["windup"] = [B.pose(t=k / 6, lean=-k * 0.4, crouch=k * 0.3, hand=(4 - k * 1.4, 10 - k * 4.2), far_hand=(1 - k * 1.4, 10 - k * 4.2)) for k in range(6)]
    a["lunge"] = [B.pose(lean=1.5, hand=(10, -6), far_hand=(7, -6)), B.pose(lean=3.0, crouch=2, hand=(14, 12), far_hand=(11, 12), crack=0.3, bx=1),
                  B.pose(lean=3.0, crouch=2.5, hand=(14, 14), far_hand=(11, 14), crack=0.7, bx=1), B.pose(lean=2.5, crouch=2, hand=(13, 13), far_hand=(10, 13),
                  crack=1.0, bx=1), B.pose(lean=1.5, crouch=1, hand=(9, 12), far_hand=(6, 12.5)), B.pose(hand=(6, 13), far_hand=(3, 13.5))]
    for k, f in enumerate(a["hurt"]):
        f["chips"] = 1 if k < 2 else 0
    a["death"] = [B.pose(lean=-2, eye=0.0, hand=(-2, 8), far_hand=(-4, 8), chips=1, light=0.8),
                  B.pose(crouch=3, eye=0.0, hand=(4, 12), far_hand=(1, 12), light=0.6), B.pose(heap=0.15), B.pose(heap=0.35),
                  B.pose(heap=0.55), B.pose(heap=0.75), B.pose(heap=1.0), B.pose(heap=1.0)]
    return a


ANIMS = _anims()


def draw(p):
    if "heap" in p:
        return P.pad(_heap(p), SIZE)
    return P.pad(B.draw(SPEC, p), SIZE)
