"""The heartsworn knight: sworn to the Heart's blood, and given more of it
than any body can hold. A tall knight in dark crimson plate, a closed helm
with a slit visor and a crest of red horsehair, a ragged tabard, and set in
the breastplate a living heart behind a grille that glows and beats, its
light leaking red through the visor. It fights with a long greatsword in a
three-strike combo: a rising cut, a heavy downward chop and a lunging
thrust. Struck, the heart flares; it dies kneeling on its sword, then
falling as the light goes out. Seen as the world is (biped.py); drawn in a
96 px frame and centred in its 128 px cell.
"""
import math

import monster_paint as P
from monsters import biped as B

SIZE = 128
PLATE = P.ramp("a43a46", "6c2230", "40141e")
DARKPLATE = P.ramp("6e3a44", "4a242c", "2e161c")
TRIM = P.ramp("e0b870", "a8823e", "6c5024")
TABARD = P.ramp("5a3440", "3c222c", "26141c")
CREST = P.ramp("ff6a5a", "d0343a", "8a1e26")
STEEL = P.ramp("e6eaf0", "aab2bc", "6c7480")
GRIP = P.ramp("7a5a3c", "523c28", "34261a")
HEART = P.H("ff3a48")
HEART_HI = P.H("ffb0a0")
SLIT = P.H("1a0a0e")


def _torso(ctx):
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    hip, neck = L["hip"], L["neck"]
    # Ragged tabard hanging to the knees, behind the near leg.
    pts = [(hip[0] - 3.5, hip[1] - 1), (hip[0] + 4.0, hip[1] - 1), (hip[0] + 4.5, hip[1] + 6.5), (hip[0] + 2.5, hip[1] + 5.0), (hip[0] + 1.0, hip[1] + 7.0),
           (hip[0] - 0.5, hip[1] + 5.0), (hip[0] - 2.5, hip[1] + 6.5), (hip[0] - 4.0, hip[1] + 4.5)]
    pic.poly([T(q) for q in pts], TABARD)
    # Breastplate and the faulds below it.
    pic.tube([T(hip), T(neck)], 9.0, 9.6, PLATE, bias=0.05)
    pic.tube([T((hip[0] - 3.8, hip[1] - 1.0)), T((hip[0] + 4.4, hip[1] - 1.2))], 3.0, 3.0, DARKPLATE)
    # Gold trim down the centre ridge.
    pic.line(T((neck[0] + 2.2, neck[1] + 1.5)), T((hip[0] + 2.6, hip[1] - 2.6)), TRIM.r[3])
    # The heart behind its grille, beating.
    beat = p.get("heart", 1.0)
    c = T((neck[0] + 1.5, neck[1] + 4.5))
    pic.blob(c[0], c[1], 2.4, 2.2, DARKPLATE, sep=True)
    if beat > 0:
        glow = HEART if beat < 1.3 else HEART_HI
        for dx, dy in ((0, 0), (-1, 0), (0, -1), (-1, -1), (1, 0), (0, 1)):
            pic.glow(c[0] + dx, c[1] + dy, glow if (dx, dy) != (0, 0) or beat < 1.3 else HEART_HI)
        pic.glow(c[0] - 0.5, c[1] - 1.5, TRIM.r[2])
        pic.glow(c[0] + 0.5, c[1] + 1.5, TRIM.r[2])
    # Pauldron on the near shoulder.
    sh = T((L["sh_n"][0] - 0.5, L["sh_n"][1] + 0.5))
    pic.blob(sh[0], sh[1], 3.6, 2.8, PLATE, bias=0.1)
    pic.px(sh[0] - 1, sh[1] - 2, TRIM.r[3])


def _head(ctx):
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]
    # The horsehair crest sweeping back.
    sway = math.sin(p.get("t", 0) * math.tau) * 0.8
    crest = [(h[0] + r * 0.2, h[1] - r * 1.0), (h[0] - r * 0.8, h[1] - r * 1.25), (h[0] - r * 1.8 - sway, h[1] - r * 0.4), (h[0] - r * 2.1 - sway, h[1] + r * 0.6)]
    pic.tube([T(q) for q in crest], 2.8, 1.4, CREST)
    c = T(h)
    pic.blob(c[0], c[1], r * 0.95, r * 1.1, PLATE, bias=0.1)
    # Face plate and the visor slit with the heart's light leaking out.
    f = [(h[0] + r * 0.15, h[1] - r * 0.7), (h[0] + r * 0.9, h[1] - r * 0.55), (h[0] + r * 0.95, h[1] + r * 0.85), (h[0] + r * 0.2, h[1] + r * 1.0)]
    pic.poly([T(q) for q in f], DARKPLATE, bias=0.25)
    s0, s1 = T((h[0] + r * 0.2, h[1] - r * 0.1)), T((h[0] + r * 0.9, h[1] - r * 0.1))
    pic.line(s0, s1, SLIT)
    if p.get("heart", 1.0) > 0:
        pic.glow(*T((h[0] + r * 0.6, h[1] - r * 0.1)), HEART)
    for k in range(2):
        q = T((h[0] + r * 0.6, h[1] + r * (0.35 + k * 0.3)))
        pic.px(q[0], q[1], DARKPLATE.r[1])
    pic.line(T((h[0] - r * 0.2, h[1] - r * 0.9)), T((h[0] + r * 0.3, h[1] + r * 0.9)), TRIM.r[2])


def _sword(ctx):
    """A long greatsword held in both hands: grip, crossguard, blade."""
    pic, J, T, p = ctx["pic"], ctx["J"], ctx["T"], ctx["p"]
    g = J["hand_n"]
    a = math.radians(p["swing"]) - T.angle
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pommel = (g[0] - ux * 4.5, g[1] - uy * 4.5)
    guard = (g[0] + ux * 2.0, g[1] + uy * 2.0)
    tip = (g[0] + ux * 24.0, g[1] + uy * 24.0)
    pic.tube([pommel, guard], 1.8, 1.8, GRIP)
    pic.blob(pommel[0], pommel[1], 1.3, 1.3, TRIM)
    pic.tube([(guard[0] - nx * 3.5, guard[1] - ny * 3.5), (guard[0] + nx * 3.5, guard[1] + ny * 3.5)], 1.8, 1.8, TRIM)
    base = (guard[0] + ux * 1.0, guard[1] + uy * 1.0)
    pic.poly([(base[0] - nx * 1.6, base[1] - ny * 1.6), (base[0] + nx * 1.6, base[1] + ny * 1.6),
              (tip[0] - ux * 3 + nx * 1.3, tip[1] - uy * 3 + ny * 1.3), tip, (tip[0] - ux * 3 - nx * 1.3, tip[1] - uy * 3 - ny * 1.3)], STEEL, bias=0.1)
    pic.line((base[0] + ux, base[1] + uy), (tip[0] - ux * 4, tip[1] - uy * 4), STEEL.r[2])
    if p.get("trail"):
        sweep = math.radians(p["trail"])
        for k in range(9):
            t = k / 8
            ang = a - sweep * (1 - t)
            q = (g[0] + math.cos(ang) * 20, g[1] + math.sin(ang) * 20)
            pic.glow(q[0], q[1], P.H("ffd0c8") if k % 2 else HEART)


def _foot(ctx, ft, near):
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = DARKPLATE if near else P.far(DARKPLATE)
    pic.tube([ft, T((lf[0] + 2.8, lf[1] - 0.3))], 3.0, 2.4, m)


SPEC = dict(leg=13.0, torso_len=12.5, head_r=4.4, arm=13.0, arm_w=3.0, leg_w=3.4, head_fwd=1.5, head_up=1.0, stride=3.2, shadow=12, sh_x=1.0,
            sh_y=2.2, skin=PLATE, arm_mat=PLATE, leg_mat=PLATE, hand_mat=DARKPLATE, torso=_torso, head_draw=_head, foot=_foot, near_gear=_sword,
            fall_dir=-1, lie=4.0)


def _anims():
    a = B.standard_anims()
    for row, frames in a.items():
        for k, f in enumerate(frames):
            f["t"] = k / len(frames)
            f["heart"] = 1.0 + (0.5 if k % 4 == 0 else 0.0)
            f["far_hand"] = (f["hand"][0] - 0.5, f["hand"][1] + 1.0)
    # On the shoulder at rest and walking.
    for row in ("idle", "walk", "rest", "scratch", "stretch"):
        for f in a[row]:
            f["swing"] = -145
            f["hand"] = (4.0, 6.0)
            f["far_hand"] = (5.5, 6.5)
    for f in a["walk"]:
        f["walk"] = 0.9
    # Drawn back low behind, ready.
    a["windup"] = [dict(f, swing=-145 + k * 50, hand=(3 - k * 1.2, 6 - k * 0.2), far_hand=(4 - k * 1.2, 6.5 - k * 0.2), crouch=k * 0.4, lean=-k * 0.4)
                   for k, f in enumerate(a["windup"])]
    # The combo: rising cut, downward chop, lunging thrust.
    combo = [(40, (8, 6), 0, 0, 0), (-75, (6, -4), 120, 1, 1), (-110, (5, -6), 0, 0, 1), (35, (9, 7), 140, 2.5, 2), (-5, (12, 2), 0, 4, 6),
             (-30, (7, 4), 0, 1, 2)]
    a["lunge"] = [dict(f, swing=sw, hand=h, far_hand=(h[0] - 1, h[1] + 0.5), trail=tr, lean=ln, bx=bx, stance=2) for f, (sw, h, tr, ln, bx) in
                  zip(a["lunge"], combo)]
    a["hurt"] = [dict(f, swing=-120, hand=(3, 4), far_hand=(4, 5), heart=1.6 - k * 0.2) for k, f in enumerate(a["hurt"])]
    # Kneeling on its sword, then falling as the light goes out.
    death = []
    for k in range(8):
        kn = min(1.0, k / 2)
        fall = max(0.0, (k - 4) / 3)
        death.append(B.pose(kneel=kn, swing=88, hand=(7, 6 + kn * 2), far_hand=(6.5, 6.5 + kn * 2), lean=1 + kn, eye=0.0, fall=fall,
                            heart=max(0.0, 1.0 - k / 5)))
    a["death"] = death
    a["rest"] = [dict(f, kneel=1.0, sit=0.0, swing=88, hand=(7, 8), far_hand=(6.5, 8.5), lean=1.5) for f in a["rest"]]
    return a


ANIMS = _anims()


def draw(p):
    return P.pad(B.draw(SPEC, p), SIZE)
