"""The crimson fiend: a lean devil of the Heartbound, skin the red of fresh
blood ridged darker along its muscles, swept-back horns, a narrow face with
white burning eyes and a lipless grin, a whip of a tail, and forearms that
end not in hands but in long curved blades of bone. It hunches with its
blades low, then whirls in a spinning slash, blades out, a ring of crimson
light round it; struck, it snarls and staggers; it dies falling to its
knees and pitching forward.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
SKIN = ramp("f06a5a", "c8423c", "962a2c", "641a20", "3e0e14")
FAR = K.darker(SKIN, 0.72)
HORN = ramp("3a2a2a", "2a1e1e", "1e1414", "140c0c", "0c0808")
BLADE = ramp("fff4e8", "e8d8c4", "c0aa90", "8e7a64", "5e5040")
EYE = C("fff8f0")
RING = [C("ffb0a0"), C("f05a50"), C("b02a30")]
OUT = C("140406")
LEATHER = ramp("6a4a3a", "4e3428", "38241c", "261812", "160e0a")
# Limbs and body thickness: it read as a thin red stick beside the others.
W = 1.35


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, step=(0.0, 0.0), near=(9.0, 6.0), far=(7.0, 7.0), spin=-1.0, ring=0.0, kneel=0.0, fall=0.0, grin=0.5, tail=0.0, eye=1.0)
    p.update(kw)
    return p


def _stalk():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-abs(math.sin(a)) * 1.2, lean=1.5, step=(math.sin(a) * 5, max(0, math.cos(a)) * 2.5), tail=math.sin(a),
                        near=(9 - math.sin(a) * 2, 6), far=(7 + math.sin(a) * 2, 7)))
    return out


ANIMS = {
    "idle": [pose(tail=math.sin(k / 4 * math.tau), by=0.4 * (k % 2)) for k in range(4)],
    "walk": _stalk(),
    "windup": [pose(lean=2 + k * 0.4, by=k * 0.5, near=(5 - k * 1.2, 9), far=(3 - k * 1.0, 9), grin=0.5 + k * 0.1) for k in range(6)],
    "lunge": [pose(spin=k / 6, ring=1.0, grin=1.0, by=1) for k in range(6)],
    "hurt": [pose(lean=-2.5, bx=-3, grin=1.0, eye=0.0, near=(4, 2), far=(2, 3)), pose(lean=-1.5, bx=-2, grin=0.8), pose(lean=-0.5, bx=-1)],
    "death": [pose(lean=-2.5, grin=1.0, eye=0.0), pose(kneel=0.4, eye=0.0), pose(kneel=0.8, eye=0.0, near=(6, 12), far=(5, 12)), pose(kneel=1.0, lean=3, eye=0.0, near=(8, 13), far=(7, 13)),
              pose(fall=0.4, eye=0.0), pose(fall=0.8, eye=0.0), pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0)],
    "rest": [pose(kneel=0.7, eye=0.5, near=(7, 12), far=(6, 12)) for _ in range(4)],
    "scratch": [pose(near=(6, -4)), pose(near=(8, -2)), pose(near=(6, -4)), pose()],
    "stretch": [pose(), pose(near=(4, -10), far=(-4, -10), lean=-1), pose(near=(4, -12), far=(-5, -12), lean=-1.5, grin=1.0), pose()],
}


def _blade(cv, el, hand, tones, out_dir=None):
    ang = math.atan2(hand[1] - el[1], hand[0] - el[0]) if out_dir is None else out_dir
    tip = (hand[0] + math.cos(ang) * 12, hand[1] + math.sin(ang) * 12)
    curve = (hand[0] + math.cos(ang) * 7 - math.sin(ang) * 3, hand[1] + math.sin(ang) * 7 + math.cos(ang) * 3)
    cv.paint(polygon([(hand[0] - math.sin(ang) * 1.6, hand[1] + math.cos(ang) * 1.6), curve, tip, (hand[0] + math.sin(ang) * 1.6, hand[1] - math.cos(ang) * 1.6)]), tones)
    cv.line((hand[0], hand[1]), tip, tones[0])


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 1, 12 + fall * 6, alpha=65)
    if fall >= 1.0:
        cv.paint(union(capsule(cx - 12, G - 3, cx + 6, G - 4, 3.6, 4.2), ellipse(cx + 10, G - 4, 4, 3.5)), SKIN)
        for x in (cx + 9, cx + 12):
            cv.paint(polygon([(x, G - 7), (x - 4, G - 11), (x + 1, G - 6)]), HORN)
        _blade(cv, (cx, G - 2), (cx + 4, G - 2), BLADE, 0.1)
        _blade(cv, (cx - 6, G - 2), (cx - 2, G - 1), K.darker(BLADE, 0.8), 3.0)
        cv.outline(OUT)
        return cv.image()
    kneel = p["kneel"] + fall
    lean = p["lean"] + fall * 6
    hip = (cx, G - 18 + p["by"] + kneel * 6)
    sh = (cx + 2 + lean, hip[1] - 13 + fall * 4)
    head = (sh[0] + 3, sh[1] - 6 + fall * 2)
    sx, up = p["step"]
    spin = p["spin"]
    # In the spin the arms sweep round the body: the near blade passes in
    # front, then behind; the far one the reverse.
    if spin >= 0:
        a = spin * math.tau
        near = (math.cos(a) * 13, -1 + math.sin(a) * 3)
        far = (math.cos(a + math.pi) * 13, -1 + math.sin(a + math.pi) * 3)
        near_front = math.sin(a) >= 0
    else:
        near, far = p["near"], p["far"]
        near_front = True
    # The tail, a whip with a barb.
    tail = [(hip[0] - 3, hip[1])]
    for k in range(1, 6):
        t = k / 5
        tail.append((hip[0] - 3 - t * 12, hip[1] + 2 - math.sin(t * 3 + p["tail"]) * 4 - t * 4))
    for a_, b_ in zip(tail, tail[1:]):
        cv.paint(capsule(a_[0], a_[1], b_[0], b_[1], 1.4, 1.0), FAR)
    tx, ty = tail[-1]
    cv.paint(polygon([(tx, ty - 2), (tx - 4, ty), (tx, ty + 2)]), FAR)

    def leg(far_, s, lift):
        tones = FAR if far_ else SKIN
        h = (hip[0] + (-1 if far_ else 1), hip[1])
        if kneel > 0.3:
            knee = (h[0] + 5, G - 2)
            foot = (h[0] - 4, G - 1.5)
        else:
            foot = (h[0] + s + 1, G - 1 - lift)
            knee = K.ik(h, foot, 8.5, 8.5, -1)
        cv.paint(union(capsule(h[0], h[1], knee[0], knee[1], 2.8 * W, 2.2 * W), capsule(knee[0], knee[1], foot[0], foot[1], 2.2 * W, 1.6 * W)), tones,
                 seam=None if far_ else tones[4], only=None if far_ else cv.body)
        cv.paint(capsule(foot[0], foot[1], foot[0] + 4, foot[1] + 0.5, 1.6, 1.0), tones)
        # A dark stripe down the back of the thigh.
        cv.line((h[0] - 1.5, h[1] + 1), (knee[0] - 1.5, knee[1]), tones[3])

    def arm(far_, off):
        tones = FAR if far_ else SKIN
        s = (sh[0] + (-3 if far_ else 1), sh[1] + 1)
        hand = (s[0] + off[0], s[1] + off[1])
        el = K.ik(s, hand, 6.5, 6.5, 1 if off[1] > -3 else -1)
        cv.paint(union(capsule(s[0], s[1], el[0], el[1], 2.4 * W, 2.0 * W), capsule(el[0], el[1], hand[0], hand[1], 2.0 * W, 1.6 * W)), tones,
                 seam=None if far_ else tones[4], only=None if far_ else cv.body)
        # A leather wrap round the forearm where the blade grows out.
        wrap = (el[0] + (hand[0] - el[0]) * 0.65, el[1] + (hand[1] - el[1]) * 0.65)
        cv.paint(capsule(wrap[0], wrap[1], hand[0], hand[1], 2.1 * W, 1.8 * W), K.darker(LEATHER, 0.8) if far_ else LEATHER)
        _blade(cv, el, hand, K.darker(BLADE, 0.8) if far_ else BLADE)

    leg(True, -sx, max(0, -up))
    if not near_front:
        arm(False, near)
    arm(True, far)
    body = union(ellipse(hip[0], hip[1] - 2, 4.5 * W, 4), capsule(hip[0], hip[1] - 3, sh[0], sh[1] + 2, 4 * W, 5.5 * W), ellipse(sh[0] + 0.5, sh[1] + 1.5, 6.5 * W, 4.5))
    cv.paint(body, SKIN)
    cv.body = body[0].copy()
    # Bone spurs along the shoulder, a dark belt and a ragged loincloth.
    for k in range(3):
        bx_ = sh[0] - 6 + k * 3
        cv.paint(polygon([(bx_ - 1, sh[1] - 1), (bx_ - 2.5, sh[1] - 4.5 - k * 0.5), (bx_ + 1, sh[1] - 1)]), BLADE)
    cv.paint(capsule(hip[0] - 5, hip[1] - 3, hip[0] + 5, hip[1] - 3.5, 1.6, 1.6), LEATHER)
    cv.put(hip[0] + 1, hip[1] - 3.5, C("c8a060"))
    cv.paint(polygon([(hip[0] - 3, hip[1] - 2), (hip[0] + 4, hip[1] - 2.5), (hip[0] + 3, hip[1] + 5), (hip[0] + 1, hip[1] + 3), (hip[0] - 1, hip[1] + 6), (hip[0] - 3, hip[1] + 3)]), LEATHER)
    # Muscle ridges and a pulsing heart-shaped wound in the chest.
    for (a_, b_) in (((sh[0] - 3, sh[1] + 4), (sh[0] + 3, sh[1] + 5)), ((sh[0] - 2, sh[1] + 7), (sh[0] + 3, sh[1] + 8)), ((hip[0] - 2, hip[1] - 4), (hip[0] + 2, hip[1] - 3))):
        cv.line(a_, b_, SKIN[3])
    cv.put(sh[0] + 1, sh[1] + 2, C("ffd0c0"), glow=True)
    # The head: narrow, horns swept back, white eyes, a lipless grin.
    hd = union(ellipse(head[0], head[1], 3.6, 4), polygon([(head[0] + 1, head[1] + 1), (head[0] + 6, head[1] + 2.5), (head[0] + 1, head[1] + 4)]))
    cv.paint(hd, SKIN, seam=SKIN[4], only=cv.body)
    for dx, h in ((-2, 9), (0.5, 7)):
        base = (head[0] + dx, head[1] - 3)
        cv.paint(polygon([(base[0] - 1.5, base[1] + 1), (base[0] - h * 0.8, base[1] - h * 0.6), (base[0] - h * 0.5, base[1] - h * 0.2), (base[0] + 1.5, base[1] + 1)]), HORN)
    if p["eye"] > 0.3:
        cv.line((head[0] + 1.5, head[1] - 0.5), (head[0] + 3, head[1] - 1), EYE, glow=True)
    g = p["grin"]
    cv.line((head[0] + 1, head[1] + 2.5), (head[0] + 5.5, head[1] + 2.2 - g), C("2a0408"))
    if g > 0.6:
        for k in range(3):
            cv.put(head[0] + 2 + k * 1.3, head[1] + 2.2 - g * k * 0.3, C("fff0e8"))
    leg(False, sx, up)
    if near_front:
        arm(False, near)
    # The spin's ring of crimson light.
    if p["ring"] > 0 and spin >= 0:
        c0 = (sh[0], sh[1] + 4)
        for k in range(30):
            a = k / 30 * math.tau
            r = 15
            x, y = c0[0] + math.cos(a) * r, c0[1] + math.sin(a) * r * 0.35
            behind = math.sin(a) < 0
            if behind and cv.layer[int(y), int(x)] >= 0:
                continue
            cv.put(x, y, RING[(k + int(spin * 30)) % 3], glow=True)
    cv.outline(OUT)
    return cv.image()
