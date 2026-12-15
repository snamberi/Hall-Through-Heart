"""A two-legged figure seen as the world is (from the side and a little
above, facing right), built on a skeleton so it can walk, crouch, swing,
reel and fall over while the light stays on its upper left.

The skeleton is laid out upright in local points (L), then turned about the
feet for a fall (T). A creature gives its proportions and materials and
paints its own torso, head and gear through callbacks; the limbs are
painted here: far arm and leg first (a tone darker), then the body, the near
leg, the head and the near arm with what it holds.

Used by the goblins, the minions and the other walking monsters.
"""
import math

import numpy as np

import monster_paint as P
from monster_paint import lerp, lerp2

G = P.GROUND


def pose(**kw):
    p = dict(bx=0.0, by=0.0, t=0.0, walk=0.0, lean=0.0, crouch=0.0, hand=(4.0, 7.0), far_hand=(-2.0, 7.5), head=0.0, eye=1.0,
             mouth=0.0, fall=0.0, sit=0.0, stance=0.0, swing=0.0, extra=0.0, step=0.0)
    p.update(kw)
    return p


def skeleton(spec, p):
    """Local joints, upright, feet on the ground."""
    s = spec
    cx = 46 + p["bx"]
    kneel = p.get("kneel", 0.0)
    leg = s["leg"] - p["crouch"] - kneel * s["leg"] * 0.4
    hip = (cx + p["lean"] * 0.25, G - leg + p["by"] - p["sit"] * s["leg"] * 0.55)
    neck = (hip[0] + p["lean"], hip[1] - s["torso_len"] + p["crouch"] * 0.25)
    head = (neck[0] + s.get("head_fwd", 1.0) + p["lean"] * 0.2 + p["head"] * 0.6, neck[1] - s["head_r"] * 0.8 - s.get("head_up", 0.0) + abs(p["head"]) * 0.2)
    sh_n = (neck[0] + s.get("sh_x", 0.5), neck[1] + s.get("sh_y", 1.5))
    sh_f = (neck[0] - s.get("sh_x", 0.5) - 1.5, neck[1] + s.get("sh_y", 1.5) - 0.5)
    # Feet: walking, the legs swing in turn; standing, apart by the stance.
    ph = p["t"] * math.tau
    stride = s.get("stride", 3.5) * p["walk"]
    fn = [hip[0] + 1.5 + p["stance"] + math.sin(ph) * stride + p["step"], G]
    ff = [hip[0] - 1.5 - p["stance"] * 0.6 - math.sin(ph) * stride, G - 1.0]
    fn[1] -= max(0.0, math.cos(ph)) * 2.2 * p["walk"]
    ff[1] -= max(0.0, -math.cos(ph)) * 2.2 * p["walk"]
    if p["sit"]:
        fn = [hip[0] + s["leg"] * 0.55, G]
        ff = [hip[0] + s["leg"] * 0.45, G - 1.0]
    hip_n = (hip[0] + 1.0, hip[1] + 0.5)
    hip_f = (hip[0] - 1.0, hip[1] - 0.5)
    th, sn = s["leg"] * 0.55, s["leg"] * 0.55
    kn = P.ik(hip_n, fn, th, sn, -1)
    kf = P.ik(hip_f, ff, th, sn, -1)
    if kneel:
        # Down on one knee: the near shin upright in front, the far knee
        # on the ground behind.
        kn = lerp2(kn, (hip_n[0] + th * 0.95, hip_n[1] + 0.8), kneel)
        fn = list(lerp2(fn, (kn[0] + 0.5, G), kneel))
        kf = lerp2(kf, (hip_f[0] + 0.5, G - 1.0), kneel)
        ff = list(lerp2(ff, (hip_f[0] - sn * 0.9, G - 0.5), kneel))
    # Arms: hands at offsets from the shoulders; walking, they swing.
    sw = math.sin(ph) * 2.2 * p["walk"] * s.get("arm_swing", 1.0)
    hn = (sh_n[0] + p["hand"][0] - sw, sh_n[1] + p["hand"][1])
    hf = (sh_f[0] + p["far_hand"][0] + sw, sh_f[1] + p["far_hand"][1])
    ua, fa = s["arm"] * 0.52, s["arm"] * 0.52
    en = P.ik(sh_n, hn, ua, fa, 1 if hn[0] >= sh_n[0] - 1 else -1)
    ef = P.ik(sh_f, hf, ua, fa, 1 if hf[0] >= sh_f[0] - 1 else -1)
    out = dict(cx=cx, hip=hip, neck=neck, head=head, sh_n=sh_n, sh_f=sh_f, hip_n=hip_n, hip_f=hip_f, knee_n=kn, knee_f=kf,
               foot_n=tuple(fn), foot_f=tuple(ff), el_n=en, el_f=ef, hand_n=hn, hand_f=hf)
    if s.get("digi"):
        # Walking on its toes: a raised hock behind, the knee forward.
        for side, f, hp in (("n", fn, hip_n), ("f", ff, hip_f)):
            hock = (f[0] - 2.8, f[1] - s["leg"] * 0.32)
            out["hock_" + side] = hock
            out["knee_" + side] = P.ik(hp, hock, s["leg"] * 0.42, s["leg"] * 0.42, -1)
    return out


def draw(spec, p):
    pic = P.Pic()
    L = skeleton(spec, p)
    fd = spec.get("fall_dir", 1) * p.get("fall_dir", 1)
    a = p["fall"] * math.pi / 2 * fd
    T = P.Frame(pivot=(L["cx"], G), angle=a, dx=-fd * p["fall"] * spec.get("fall_shift", 2.0), dy=-p["fall"] * spec.get("lie", 2.5))
    J = {k: (T(v) if isinstance(v, tuple) else v) for k, v in L.items()}
    fd = spec.get("fall_dir", 1) * p.get("fall_dir", 1)
    pic.shadow(J["cx"] - fd * spec["leg"] * p["fall"] * 0.9, spec.get("shadow", 9) * (1 + p["fall"] * 0.9), alpha=62)
    skin = spec["skin"]
    farskin = P.far(skin)
    limb_n = spec.get("arm_mat", skin)
    limb_f = P.far(limb_n)
    legm = spec.get("leg_mat", skin)
    w_arm, w_leg = spec.get("arm_w", 2.6), spec.get("leg_w", 3.0)
    ctx = dict(pic=pic, L=L, J=J, T=T, p=p, spec=spec)

    def arm(near):
        sh, el, hd = (J["sh_n"], J["el_n"], J["hand_n"]) if near else (J["sh_f"], J["el_f"], J["hand_f"])
        if "arm_draw" in spec:
            spec["arm_draw"](ctx, near, sh, el, hd)
            return
        w = w_arm / 2
        # The round of the shoulder, the upper arm narrowing to the elbow,
        # the forearm swelling just below it and tapering to the wrist.
        up, fo = lerp2(sh, el, 0.45), lerp2(el, hd, 0.3)
        wr = lerp2(el, hd, 0.86)
        pic.limb([(sh[0], sh[1], w * 1.25, w * 1.15), (up[0], up[1], w * 1.0, w * 1.0), (el[0], el[1], w * 0.82, w * 0.88),
                  (fo[0], fo[1], w * 1.0, w * 0.92), (wr[0], wr[1], w * 0.7, w * 0.7)], limb_n if near else limb_f)
        hand_mat = spec.get("hand_mat", skin)
        hm = hand_mat if near else P.far(hand_mat)
        # A hand, not a ball: the fist a little longer than wide, turned
        # along the forearm, the thumb over it.
        dx, dy = hd[0] - el[0], hd[1] - el[1]
        d = max(1e-3, math.hypot(dx, dy))
        ux, uy = dx / d, dy / d
        a = (hd[0] - ux * 0.6, hd[1] - uy * 0.6)
        b = (hd[0] + ux * w * 0.9, hd[1] + uy * w * 0.9)
        pic.limb([(a[0], a[1], w * 1.0, w * 0.95), (b[0], b[1], w * 0.85, w * 0.8)], hm, sep=True)
        if near:
            pic.px(hd[0] + uy * w * 0.9 + ux * 0.3, hd[1] - ux * w * 0.9 + uy * 0.3, hm.r[3])

    def leg(near):
        hp, kn, ft = (J["hip_n"], J["knee_n"], J["foot_n"]) if near else (J["hip_f"], J["knee_f"], J["foot_f"])
        m = legm if near else P.far(legm)
        w = w_leg / 2
        if "leg_draw" in spec:
            spec["leg_draw"](ctx, near, hp, kn, ft)
        elif spec.get("digi"):
            hk = J["hock_n" if near else "hock_f"]
            th, sh_ = lerp2(hp, kn, 0.45), lerp2(kn, hk, 0.4)
            pic.limb([(hp[0], hp[1], w * 1.25, w * 1.35), (th[0], th[1], w * 1.15, w * 1.2), (kn[0], kn[1], w * 0.85, w * 0.9),
                      (sh_[0], sh_[1], w * 0.8, w * 0.9), (hk[0], hk[1], w * 0.62, w * 0.62), (ft[0], ft[1], w * 0.55, w * 0.55)], m)
        else:
            # The thigh full at the hip, narrowing to the knee; the calf
            # swelling behind the shin; a slim ankle.
            th, ca, an = lerp2(hp, kn, 0.45), lerp2(kn, ft, 0.32), lerp2(kn, ft, 0.85)
            pic.limb([(hp[0], hp[1], w * 1.2, w * 1.25), (th[0], th[1], w * 1.12, w * 1.12), (kn[0], kn[1], w * 0.9, w * 0.82),
                      (ca[0], ca[1], w * 0.82, w * 1.08), (an[0], an[1], w * 0.62, w * 0.62), (ft[0], ft[1], w * 0.64, w * 0.64)], m)
        if "foot" in spec:
            spec["foot"](ctx, ft, near)
        else:
            fm = spec.get("foot_mat", legm)
            # A foot: the heel behind the ankle, the sole flat, the toe
            # rounded in front.
            lf = L["foot_n" if near else "foot_f"]
            w = w_leg / 2
            pts = [(lf[0] - w * 0.9, lf[1] - w * 1.4), (lf[0] + w * 0.6, lf[1] - w * 1.3), (lf[0] + w * 1.6 + 1.2, lf[1] - w * 0.7),
                   (lf[0] + w * 1.8 + 1.5, lf[1] + 0.2), (lf[0] - w * 1.0, lf[1] + 0.2)]
            mask = P.polym(pic.cv, _smooth([T(q) for q in pts])) & (pic.cv.YY <= pic.cv.foot)
            pic.lay(mask, np.full(mask.shape, 2), fm if near else P.far(fm), True)

    if "behind" in spec:
        spec["behind"](ctx)
    if "far_gear" in spec:
        spec["far_gear"](ctx)
    arm(False)
    leg(False)
    spec["torso"](ctx)
    leg(True)
    if "over_legs" in spec:
        spec["over_legs"](ctx)
    spec["head_draw"](ctx)
    if "near_gear_back" in spec:
        spec["near_gear_back"](ctx)
    arm(True)
    if "near_gear" in spec:
        spec["near_gear"](ctx)
    return pic.finish()


def _smooth(pts):
    import beast_paint
    return beast_paint.spline(pts)


def spear_line(ctx, grip, angle, back, front):
    """Points of a pole held at `grip`, pointing at `angle` (radians, 0 =
    right, turned with the figure), `back` px behind the grip and `front`
    px in front."""
    a = angle - ctx["T"].angle
    ux, uy = math.cos(a), math.sin(a)
    return (grip[0] - ux * back, grip[1] - uy * back), (grip[0] + ux * front, grip[1] + uy * front)


def standard_anims(kind="melee"):
    """Rows for a walking melee figure; creatures adjust or replace them."""
    idle = [pose(by=[0, 0.4, 0.8, 0.4][k], head=[0, 0, 0.5, 0][k]) for k in range(4)]
    walk = [pose(t=k / 8, walk=1.0, by=-0.6 * abs(math.sin(k / 8 * math.tau)), lean=1.0) for k in range(8)]
    windup = [pose(lean=-k * 0.5, crouch=k * 0.3, hand=(-1 - k * 0.8, 2 - k * 1.2), mouth=k / 5) for k in range(6)]
    lunge = [pose(lean=2.5, bx=2, hand=(9, 1), mouth=1, stance=2), pose(lean=3, bx=4, hand=(11, 3), mouth=1, stance=3),
             pose(lean=2.5, bx=4, hand=(10, 5), mouth=0.6, stance=3), pose(lean=1.5, bx=3, hand=(8, 6), stance=2), pose(lean=0.5, bx=1, stance=1), pose()]
    hurt = [pose(lean=-3, bx=-3, eye=0.0, mouth=1, hand=(-3, 3), far_hand=(-5, 2)), pose(lean=-2, bx=-2, eye=0.0, mouth=0.5), pose(lean=-0.5, bx=-1)]
    death = [pose(lean=-3, eye=0.0, mouth=1, hand=(-4, 2)), pose(fall=0.15, eye=0.0, mouth=1, crouch=1), pose(fall=0.35, eye=0.0, crouch=1.5),
             pose(fall=0.6, eye=0.0, crouch=1.5), pose(fall=0.85, eye=0.0), pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0, by=0.3), pose(fall=1.0, eye=0.0, by=0.3)]
    rest = [pose(sit=1.0, eye=e, lean=0.5, hand=(4, 6), far_hand=(2, 6)) for e in (1.0, 1.0, 0.0, 0.0)]
    scratch = [pose(hand=(2, -6), head=0.8), pose(hand=(3, -7), head=0.8), pose(hand=(2, -6), head=0.8), pose()]
    stretch = [pose(), pose(hand=(2, -9), far_hand=(-1, -9), mouth=0.5), pose(hand=(2, -10), far_hand=(-1, -10), mouth=1.0, lean=-1), pose(hand=(3, 2))]
    return {"idle": idle, "walk": walk, "windup": windup, "lunge": lunge, "hurt": hurt, "death": death, "rest": rest, "scratch": scratch,
            "stretch": stretch}
