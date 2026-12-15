"""The bones of a skeleton, shared by the skeletal minions (bone_archer.py,
bound_archer.py): a skull in profile with a deep socket, a nasal hole, a
row of teeth and a jaw that drops; a spine, a ribcage with dark gaps
between the ribs and a pelvis; thin bones with knobbly joints, and bony
fingers and feet. Each minion dresses them its own way.

Drawn through biped.py's callbacks: torso(), skull() from a head_draw,
and arm()/leg()/foot() as arm_draw/leg_draw/foot.
"""
import math

import monster_paint as P


def _unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = math.hypot(dx, dy) or 1.0
    return dx / d, dy / d


def arm(ctx, near, sh, el, hd, mat):
    """Upper arm and forearm as thin bones, a knob at the elbow, three
    bony fingers spread from the wrist."""
    pic = ctx["pic"]
    m = mat if near else P.far(mat)
    pic.bone([sh, el, hd], [1.4, 1.1, 1.0], m, bias=0.3, lo=2)
    pic.blob(el[0], el[1], 1.0, 1.0, m, sep=False)
    ux, uy = _unit(el, hd)
    for k, a in enumerate((-0.5, 0.0, 0.45)):
        c, s = math.cos(a), math.sin(a)
        fx, fy = ux * c - uy * s, ux * s + uy * c
        tip = (hd[0] + fx * 2.2, hd[1] + fy * 2.2)
        pic.line(hd, tip, m.r[3 if k == 1 else 2], solid_only=False)


def leg(ctx, near, hp, kn, ft, mat):
    """Thigh bone and shin as thin bones, a round kneecap."""
    pic = ctx["pic"]
    m = mat if near else P.far(mat)
    ank = (ft[0], ft[1] - 1.2)
    pic.bone([hp, kn, ank], [1.6, 1.3, 1.1], m, bias=0.3, lo=2)
    ux, uy = _unit(hp, kn)
    pic.blob(kn[0] + 0.4, kn[1], 1.2, 1.1, m, sep=False)


def foot(ctx, ft, near, mat):
    """A long bony foot, heel to toes."""
    pic, T, L = ctx["pic"], ctx["T"], ctx["L"]
    lf = L["foot_n" if near else "foot_f"]
    m = mat if near else P.far(mat)
    heel, toe = T((lf[0] - 0.8, lf[1] - 0.6)), T((lf[0] + 2.8, lf[1] - 0.3))
    pic.tube([heel, toe], 1.8, 1.2, m, sep=False)
    pic.px(*T((lf[0] + 1.5, lf[1] - 1.0)), m.r[1])


def torso(ctx, mat, dark, hollow=None):
    """A spine curving back between neck and hips; a ribcage hung from it,
    deepest at the chest, with dark gaps between three ribs; a pelvis with
    its socket."""
    pic, L, T = ctx["pic"], ctx["L"], ctx["T"]
    hx, hy = L["hip"]
    nx, ny = L["neck"]
    hollow = hollow or P.ramp("5a5048", "3a322e", "241e1c")
    tl = max(6.0, hy - ny)
    mid = ((hx + nx) / 2 - 1.0, (hy + ny) / 2)
    # The ribcage: a dark hollow, deepest at the chest, crossed by pale
    # ribs curving down from the spine to the breastbone.
    top, bot = ny + 0.6, ny + tl * 0.64
    cage = [(nx - 1.8, top), (nx + 1.5, top - 0.5), (nx + 3.6, top + tl * 0.18), (nx + 3.8, top + tl * 0.38),
            (nx + 2.6, bot), (nx + 0.2, bot + 0.6), (nx - 1.8, bot - 0.4), (nx - 2.2, top + tl * 0.3)]
    pic.form([T(q) for q in cage], hollow, sep=False, lo=1, hi=2)
    n = 3
    for k in range(n):
        y = top + 0.4 + (bot - top - 0.6) * k / (n - 1)
        bulge = 1.0 - abs(k - 1.2) * 0.25
        pts = [(nx - 1.6, y - 0.6), (nx + 1.0, y + 0.1), (nx + 2.4 + bulge, y + 0.9)]
        for a, b in zip(pts, pts[1:]):
            pic.line(T(a), T(b), mat.r[4 if k < 2 else 3])
    # The spine along the back, notched into vertebrae.
    pic.bone([T((hx - 0.5, hy)), T(mid), T((nx - 1.0, ny + 0.5))], [1.6, 1.6, 1.4], mat, bias=0.3, lo=2)
    for k in range(5):
        t = (k + 0.5) / 5
        q = P.lerp2((nx - 1.0, ny + 0.5), mid, t * 2) if t < 0.5 else P.lerp2(mid, (hx - 0.5, hy), t * 2 - 1)
        pic.px(*T((q[0] + 0.6, q[1])), mat.r[1])
    # The pelvis: a wing of bone and its dark socket.
    pel = [(hx - 2.2, hy - 1.0), (hx - 0.3, hy - 2.2), (hx + 2.2, hy - 1.4), (hx + 2.4, hy + 0.6), (hx + 0.6, hy + 1.6), (hx - 1.6, hy + 0.9)]
    pic.form([T(q) for q in pel], mat, bias=0.3, lo=2)
    pic.px(*T((hx + 0.6, hy - 0.2)), dark)
    pic.px(*T((hx + 0.6, hy + 0.8)), dark)


def skull(ctx, h, r, mat, dark, glow, mouth=0.0, eye=1.0, socket=True):
    """A skull in profile facing right: a round cranium, a deep socket with
    a cold light in it, the nasal hole, a row of upper teeth, and a jaw
    that drops as `mouth` opens."""
    pic, T = ctx["pic"], ctx["T"]

    def Q(dx, dy):
        return T((h[0] + dx * r, h[1] + dy * r))

    m = mouth * 0.35
    jaw = [(-0.15, 0.45 + m), (0.55, 0.5 + m), (0.95, 0.58 + m), (0.9, 0.85 + m), (0.35, 1.0 + m), (-0.1, 0.85 + m)]
    pic.form([Q(*q) for q in jaw], mat, bias=0.3, lo=2)
    cran = [(-0.9, 0.2), (-0.85, -0.55), (-0.3, -1.0), (0.45, -0.98), (0.95, -0.5), (1.08, 0.05), (1.0, 0.45),
            (0.6, 0.6), (0.1, 0.62), (-0.45, 0.55)]
    pic.form([Q(*q) for q in cran], mat, bias=0.35, lo=2)
    # The cheekbone's edge and the hollow under it.
    pic.line(Q(0.05, 0.3), Q(0.45, 0.38), mat.r[1])
    # Teeth: a dark seam with pale teeth along it.
    a, b = Q(0.3, 0.6), Q(1.0, 0.6)
    pic.line(a, b, dark)
    n = int(abs(b[0] - a[0]))
    for k in range(0, n + 1, 2):
        pic.px(a[0] + k, a[1] - 1, mat.r[4])
    if mouth > 0.3:
        pic.line(Q(0.35, 0.6 + m), Q(0.9, 0.62 + m), dark)
    # The nasal hole.
    pic.px(*Q(0.98, 0.18), dark)
    if socket:
        e = Q(0.42, -0.18)
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)):
            pic.px(e[0] + dx, e[1] + dy, dark)
        if eye > 0.5:
            pic.glow(e[0] + 1, e[1], glow)
    return Q
