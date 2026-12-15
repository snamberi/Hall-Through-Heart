"""The heartsworn knight: sworn to the Heart's blood, and given more of it
than any body can hold. A tall knight in blackened plate under a crimson
tabard and cape, a great helm with a slit visor and a crest of red
horsehair, layered pauldrons edged in gold, and set in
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
PLATE = P.ramp("8a92a4", "545c70", "2c3044")       # blackened steel
DARKPLATE = P.ramp("6a7084", "3e4456", "22263a")
TRIM = P.ramp("f0cc78", "b88a3a", "6c5024")
TABARD = P.ramp("c8404a", "8a2232", "4e1420")      # crimson cloth
CAPE = P.ramp("9a3040", "641c2a", "3a1018")
CREST = P.ramp("ff6a5a", "d0343a", "8a1e26")
STEEL = P.ramp("e6eaf0", "aab2bc", "6c7480")
GRIP = P.ramp("7a5a3c", "523c28", "34261a")
HEART = P.H("ff3a48")
HEART_HI = P.H("ffb0a0")
SLIT = P.H("1a0a0e")


def _behind(ctx):
    """The crimson cape hanging from the shoulders, its hem torn."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    n, h = L["neck"], L["hip"]
    flap = math.sin(p.get("t", 0) * math.tau) * 1.4 * p["walk"]
    pts = [(n[0] - 2.0, n[1] - 0.5), (n[0] - 5.5, n[1] + 3.0), (h[0] - 7.5 - flap, h[1] + 7.0), (h[0] - 5.5 - flap, h[1] + 6.0),
           (h[0] - 4.0 - flap * 0.6, h[1] + 8.0), (h[0] - 2.5, h[1] + 5.0), (h[0] - 0.5, h[1] - 1.0), (n[0] + 1.0, n[1] + 2.0)]
    pic.form([T(q) for q in pts], CAPE, bias=0.0)


def _torso(ctx):
    """A breastplate with a ridge down its middle, swelling at the chest
    and nipped at the waist; two lames of fauld below it; the heart behind
    a gold grille in the chest."""
    pic, L, T, p = ctx["pic"], ctx["L"], ctx["T"], ctx["p"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    chest = [(hx - 3.6, hy - 1.0), (hx - 4.2, hy - 5.0), (nx - 4.4, ny + 3.0), (nx - 3.0, ny - 0.5), (nx + 2.0, ny - 0.6),
             (nx + 4.8, ny + 3.0), (nx + 4.6, ny + 6.5), (hx + 3.6, hy - 4.0), (hx + 3.8, hy - 1.0)]
    pic.form([T(q) for q in chest], PLATE, bias=0.1)
    pic.crease([T((nx + 2.6, ny + 0.5)), T((nx + 3.6, ny + 4.0)), T((hx + 2.4, hy - 3.0))], PLATE, 4)
    pic.crease([T((nx - 2.0, ny + 1.0)), T((nx - 2.4, ny + 5.0)), T((hx - 2.0, hy - 3.0))], PLATE, 1)
    # Faulds: two lames overlapping down to the hips.
    for k in range(2):
        y = hy - 1.6 + k * 1.8
        pic.tube([T((hx - 4.0 + k * 0.3, y)), T((hx + 4.2 - k * 0.3, y - 0.3))], 2.2, 2.2, DARKPLATE, bias=0.1)
    pic.line(T((hx - 3.8, hy - 2.6)), T((hx + 4.0, hy - 2.9)), TRIM.r[3])
    # The heart behind its grille, beating.
    beat = p.get("heart", 1.0)
    c = T((nx + 1.8, ny + 4.0))
    pic.blob(c[0], c[1], 2.4, 2.3, P.ramp("4a1a22", "30101a", "1c0810"), sep=True, lo=1, hi=2)
    if beat > 0:
        glow = HEART if beat < 1.3 else HEART_HI
        for dx, dy in ((0, 0), (-1, 0), (0, -1), (-1, -1), (1, 0), (0, 1), (1, -1), (-1, 1)):
            pic.glow(c[0] + dx, c[1] + dy, HEART_HI if (dx, dy) == (0, -1) and beat >= 1.3 else glow)
    for dx in (-1.6, 1.6):
        pic.glow(c[0] + dx, c[1], TRIM.r[3])
    pic.glow(c[0], c[1] - 2.2, TRIM.r[3])
    pic.glow(c[0], c[1] + 2.2, TRIM.r[2])


def _over_legs(ctx):
    """The tabard's front panel hanging from the belt between the legs,
    a heart sewn on it in gold, its hem ragged; knee cops on the knees."""
    pic, L, T, J, p = ctx["pic"], ctx["L"], ctx["T"], ctx["J"], ctx["p"]
    hx, hy = L["hip"]
    sway = math.sin(p.get("t", 0) * math.tau) * 0.8 * p["walk"]
    pts = [(hx - 1.4, hy - 2.0), (hx + 3.0, hy - 2.2), (hx + 3.6 + sway, hy + 6.0), (hx + 2.4 + sway, hy + 5.0), (hx + 1.4 + sway, hy + 6.6),
           (hx + 0.2 + sway, hy + 5.0), (hx - 1.0 + sway, hy + 6.2)]
    pic.form([T(q) for q in pts], TABARD, bias=0.05)
    pic.line(T((hx - 1.2, hy - 0.4)), T((hx + 3.2, hy - 0.6)), TRIM.r[2])
    k = T((hx + 1.0, hy + 2.4))
    for dx, dy in ((-1, 0), (1, 0), (0, 1), (-1, -1), (1, -1)):
        pic.px(k[0] + dx, k[1] + dy, TRIM.r[3])
    kn = J["knee_n"]
    pic.blob(kn[0] + 0.8, kn[1], 1.8, 1.6, PLATE, bias=0.3)
    pic.px(kn[0] + 1.2, kn[1] - 0.8, PLATE.r[4])


def _head(ctx):
    """A great helm: a flat crown, the face drawn forward to a ridge, a
    dark slit across it where the heart's light shows, breaths below; a
    gold cross down the face; a crest of red horsehair sweeping back."""
    pic, L, T, p, s = ctx["pic"], ctx["L"], ctx["T"], ctx["p"], ctx["spec"]
    h, r = L["head"], s["head_r"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    sway = math.sin(p.get("t", 0) * math.tau) * 0.15
    pic.tube([Q(0.0, -1.15), Q(-0.9, -1.4), Q(-1.8 - sway, -0.7), Q(-2.2 - sway, 0.5)], 3.0, 1.4, CREST, bias=0.2)
    helm = [(-0.95, 0.9), (-1.0, -0.6), (-0.7, -1.1), (0.5, -1.15), (0.95, -0.8), (1.15, 0.0), (1.05, 0.9), (0.3, 1.15)]
    pic.form([Q(*q) for q in helm], PLATE, bias=0.15)
    pic.crease([Q(0.15, -1.05), Q(0.85, -0.55)], PLATE, 4)
    # The slit, glowing.
    pic.line(Q(0.2, -0.15), Q(1.12, -0.15), SLIT)
    pic.line(Q(0.25, 0.0), Q(1.1, 0.0), SLIT)
    if p.get("heart", 1.0) > 0:
        pic.glow(*Q(0.75, -0.15), HEART)
        pic.glow(*Q(0.95, -0.15), HEART_HI if p.get("heart", 1.0) >= 1.3 else HEART)
    # Breaths, and the gold cross.
    for k in range(3):
        pic.px(*Q(0.75 + (k % 2) * 0.25, 0.45 + k * 0.17), SLIT)
    pic.line(Q(0.55, -0.95), Q(0.55, 1.0), TRIM.r[2])
    pic.line(Q(0.1, 0.25), Q(1.05, 0.25), TRIM.r[2])


def _pauldron(ctx):
    """Layered plates over the near shoulder, edged in gold."""
    pic, J = ctx["pic"], ctx["J"]
    sh = J["sh_n"]
    for k, (dy, rx) in enumerate(((-0.6, 4.0), (1.6, 3.4), (3.4, 2.6))):
        pic.blob(sh[0] - 0.4, sh[1] + dy, rx, 2.2, PLATE if k == 0 else DARKPLATE, bias=0.3)
    pic.line((sh[0] - 3.6, sh[1] + 0.8), (sh[0] + 3.2, sh[1] + 0.6), TRIM.r[3])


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


def _near_gear(ctx):
    _pauldron(ctx)
    _sword(ctx)


def _foot(ctx, ft, near):
    """A sabaton: pointed, plated."""
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = DARKPLATE if near else P.far(DARKPLATE)
    pic.form([T((lf[0] - 1.6, lf[1] - 2.6)), T((lf[0] + 1.4, lf[1] - 2.4)), T((lf[0] + 4.2, lf[1] - 0.8)), T((lf[0] + 4.4, lf[1] + 0.3)),
              T((lf[0] - 1.8, lf[1] + 0.3))], m, bias=0.1)


SPEC = dict(leg=13.0, torso_len=12.5, head_r=4.6, arm=13.0, arm_w=3.2, leg_w=3.6, head_fwd=1.5, head_up=1.0, stride=3.2, shadow=12, sh_x=1.0,
            sh_y=2.2, skin=PLATE, arm_mat=PLATE, leg_mat=DARKPLATE, hand_mat=DARKPLATE, torso=_torso, head_draw=_head, foot=_foot,
            behind=_behind, over_legs=_over_legs, near_gear=_near_gear, fall_dir=-1, lie=4.0)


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
