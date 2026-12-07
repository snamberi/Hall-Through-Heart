"""The bone archer: a skeleton in a tattered hood and a scrap of cloak, a
quiver of black-fletched arrows on its back and a long bow of dark wood.
Its ribs, spine and long bones are drawn bone by bone; two cold points
burn in its sockets. It nocks, draws the string back to its jaw and
looses; struck, it rattles back; it dies collapsing into a heap of bones
with its bow across them.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
BONE = ramp("f4ecd8", "dcd0b4", "b8a888", "8a7c60", "5e5240")
FAR = K.darker(BONE, 0.72)
CLOTH = ramp("6a6474", "524c5c", "3c3846", "2a2632", "1a1820")
WOOD = ramp("8a6444", "6a4a30", "4c3420", "342416", "22180e")
STRING = C("d8d0c0")
EYE = C("9af0ff")
OUT = C("16120e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, draw=0.0, arrow=0, loosed=0.0, step=(0.0, 0.0), rattle=0.0, fall=0.0, eye=1.0, head=0.0)
    p.update(kw)
    return p


def _walk():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=-abs(math.sin(a)) * 1.0, step=(math.sin(a) * 4, max(0, math.cos(a)) * 2), lean=0.3, head=math.sin(a) * 0.5))
    return out


ANIMS = {
    "idle": [pose(), pose(by=0.5), pose(by=1, head=0.5), pose(by=0.5)],
    "walk": _walk(),
    "windup": [pose(draw=k / 5, lean=-k * 0.2, arrow=1) for k in range(6)],
    "lunge": [pose(draw=0.0, loosed=0.3, arrow=0, lean=0.5), pose(draw=0.0, loosed=0.7, arrow=0, lean=0.8), pose(draw=0.0, loosed=1.0, arrow=0, lean=0.5),
              pose(arrow=0, lean=0.2), pose(arrow=0), pose()],
    "hurt": [pose(rattle=1.0, bx=-3, eye=0.0, lean=-2), pose(rattle=0.5, bx=-2, eye=0.0, lean=-1), pose(rattle=0.1, bx=-1)],
    "death": [pose(rattle=1.0, eye=0.0, lean=-2), pose(fall=0.2, eye=0.0), pose(fall=0.4, eye=0.0), pose(fall=0.6, eye=0.0), pose(fall=0.8, eye=0.0),
              pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0), pose(fall=1.0, eye=0.0)],
    "rest": [pose(by=2, eye=0.5, head=1), pose(by=2, eye=0.5, head=1.2), pose(by=2, eye=0.2, head=1.4), pose(by=2, eye=0.5, head=1.2)],
    "scratch": [pose(head=-1), pose(head=1), pose(head=-1), pose()],
    "stretch": [pose(), pose(lean=-1, draw=0.3, arrow=1), pose(lean=-1.5, draw=0.5, arrow=1), pose()],
}


def _bone(cv, a, b, r, tones):
    """A long bone: a shaft with knobbed ends."""
    cv.paint(capsule(a[0], a[1], b[0], b[1], r, r * 0.9), tones)
    cv.paint(ellipse(a[0], a[1], r + 0.6, r + 0.6), tones)
    cv.paint(ellipse(b[0], b[1], r + 0.5, r + 0.5), tones)


def _heap(cv, cx, G, fall):
    """The pile it falls into: skull, ribs, long bones and the bow."""
    k = min(1.0, (fall - 0.5) * 2) if fall > 0.5 else 0.0
    for (a, b) in (((cx - 12, G - 2), (cx - 3, G - 4)), ((cx - 2, G - 2), (cx + 8, G - 3)), ((cx - 7, G - 5), (cx + 2, G - 1)), ((cx + 4, G - 5), (cx + 12, G - 2))):
        _bone(cv, a, b, 1.1, BONE)
    for j in range(4):
        cv.paint(capsule(cx - 6 + j * 3, G - 6 + abs(j - 1.5), cx - 4 + j * 3, G - 2, 0.8, 0.7), BONE)
    cv.paint(polygon([(cx - 16, G - 1), (cx + 14, G - 3), (cx + 14, G - 2), (cx - 16, G)]), WOOD)
    sk = (cx + 9 - k * 2, G - 5)
    cv.paint(union(ellipse(sk[0], sk[1], 4, 3.5), ellipse(sk[0] + 2, sk[1] + 2, 2.4, 1.6)), BONE)
    cv.flat(ellipse(sk[0] + 1, sk[1] - 0.5, 1.2, 1.2)[0], C("100c0a"))
    cv.paint(polygon([(cx - 12, G), (cx - 6, G - 7), (cx + 2, G - 6), (cx + 5, G)], nx=-0.2, ny=-0.5), CLOTH)


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 44 + p["bx"]
    fall = p["fall"]
    cv.shadow(cx + 1, 12 + fall * 5, alpha=65)
    if fall >= 0.5:
        _heap(cv, cx, G, fall)
        cv.outline(OUT)
        return cv.image()
    sink = fall * 14
    rat = p["rattle"]
    lean = p["lean"]
    hip = (cx, G - 17 + p["by"] + sink)
    sh = (cx + 1 + lean, hip[1] - 13 + sink * 0.3)
    head = (sh[0] + 2 + p["head"] * 0.5 + rat * -1, sh[1] - 6)
    # The quiver on its back, black-fletched arrows in it.
    q = (sh[0] - 5, sh[1] + 1)
    cv.paint(polygon([(q[0] - 2, q[1] - 4), (q[0] + 2, q[1] - 5), (q[0] + 1, q[1] + 9), (q[0] - 3, q[1] + 8)], nx=-0.3), WOOD)
    for k in range(3):
        cv.line((q[0] - 1 + k, q[1] - 5), (q[0] - 2 + k, q[1] - 9 - k), CLOTH[3])
        cv.put(q[0] - 2 + k, q[1] - 10 - k, CLOTH[4])
    # Far leg.
    sx, up = p["step"]
    foot_far = (hip[0] - sx - 1, G - 1 - (max(0, -up)))
    knee = K.ik((hip[0] - 1, hip[1]), foot_far, 8, 8, -1)
    _bone(cv, (hip[0] - 1, hip[1]), knee, 1.0, FAR)
    _bone(cv, knee, foot_far, 0.9, FAR)
    # The tattered cloak hanging behind.
    cv.paint(polygon([(sh[0] - 3, sh[1] - 1), (sh[0] + 1, sh[1] - 1), (hip[0] - 3, hip[1] + 6), (hip[0] - 6, hip[1] + 9), (hip[0] - 8, hip[1] + 5)], nx=-0.3), CLOTH)
    # Pelvis, spine, ribs.
    cv.paint(union(ellipse(hip[0], hip[1], 4, 2.5), polygon([(hip[0] - 4, hip[1] - 1), (hip[0] + 4, hip[1] - 1), (hip[0] + 2, hip[1] + 2.5), (hip[0] - 2, hip[1] + 2.5)])), BONE)
    for k in range(5):
        t = k / 4
        x, y = K.lerp(hip[0], sh[0], t), K.lerp(hip[1] - 2, sh[1] + 2, t)
        cv.paint(ellipse(x, y, 1.1, 0.9), BONE)
    for k in range(4):
        y = sh[1] + 2 + k * 2
        cv.paint(polygon([(sh[0] - 3.5 + k * 0.3, y), (sh[0] + 3.5 - k * 0.4, y - 0.5), (sh[0] + 3 - k * 0.4, y + 1), (sh[0] - 3 + k * 0.3, y + 1.2)], ny=-0.3), BONE)
    cv.paint(ellipse(sh[0], sh[1], 4.2, 1.6), BONE)
    cv.body = cv.layer >= 0
    # Far arm: the bow arm, held out straight, gripping the bow.
    bow_hand = (sh[0] + 11, sh[1] + 1)
    _bone(cv, (sh[0] - 1, sh[1]), (sh[0] + 5, sh[1] + 0.5), 0.9, FAR)
    _bone(cv, (sh[0] + 5, sh[1] + 0.5), bow_hand, 0.8, FAR)
    # The bow: a long curved stave, its string pulled back to the jaw.
    draw_k = p["draw"]
    top = (bow_hand[0] - 3 - draw_k * 1.5, bow_hand[1] - 15)
    bot = (bow_hand[0] - 3 - draw_k * 1.5, bow_hand[1] + 15)
    for k in range(21):
        t = k / 20
        x = bow_hand[0] - 3 * (2 * t - 1) ** 2 - draw_k * 1.5 * (2 * t - 1) ** 2
        y = K.lerp(top[1], bot[1], t)
        cv.paint(ellipse(x, y, 1.0, 1.0), WOOD)
    nock = (bow_hand[0] - 3 - 9 * draw_k, bow_hand[1])
    cv.line(top, nock, STRING)
    cv.line(nock, bot, STRING)
    if p["arrow"]:
        tip = (nock[0] + 18, nock[1])
        cv.line(nock, tip, WOOD[1])
        cv.paint(polygon([(tip[0], tip[1] - 1.5), (tip[0] + 3, tip[1]), (tip[0], tip[1] + 1.5)]), [C("c8ccd4"), C("a8acb4"), C("888c94"), C("686c74"), C("484c54")])
        cv.line((nock[0], nock[1] - 1), (nock[0] + 2, nock[1] - 2), CLOTH[3])
        cv.line((nock[0], nock[1] + 1), (nock[0] + 2, nock[1] + 2), CLOTH[3])
    x = bow_hand[0] + 6 + p["loosed"] * 30
    if p["loosed"] and x + 17 < K.F:   # gone once it leaves the frame
        cv.line((x, bow_hand[1]), (x + 14, bow_hand[1]), WOOD[1])
        cv.put(x + 15, bow_hand[1], C("c8ccd4"))
        for k in range(3):
            cv.put(x - 3 - k * 3, bow_hand[1], STRING[:3] + (140 - k * 40,))
    # The skull under its hood: jaw, sockets with cold points.
    cv.paint(polygon([(head[0] - 6, head[1] + 3), (head[0] - 4, head[1] - 6), (head[0] + 2, head[1] - 7), (head[0] + 5, head[1] - 3), (head[0] + 4, head[1] + 1),
                      (head[0] - 1, head[1] + 4)], nx=-0.2, ny=-0.4), CLOTH)
    skull = union(ellipse(head[0] + 1, head[1], 3.6, 3.4), ellipse(head[0] + 2.5, head[1] + 2.5, 2.2, 1.8))
    cv.paint(skull, BONE, seam=CLOTH[4], only=cv.body)
    cv.flat(ellipse(head[0] + 2.2, head[1] - 0.5, 1.2, 1.2)[0], C("100c0a"))
    if p["eye"] > 0.3:
        cv.put(head[0] + 2.2, head[1] - 0.5, EYE, glow=True)
    cv.put(head[0] + 4, head[1] + 1.5, C("100c0a"))
    for k in range(3):
        cv.put(head[0] + 1.5 + k, head[1] + 3.5, BONE[3] if k % 2 else BONE[1])
    # Near leg, with the bones of the foot.
    foot = (hip[0] + sx + 1, G - 1 - up)
    knee = K.ik((hip[0] + 1, hip[1] + 1), foot, 8, 8, -1)
    _bone(cv, (hip[0] + 1, hip[1] + 1), knee, 1.1, BONE)
    _bone(cv, knee, foot, 1.0, BONE)
    cv.paint(capsule(foot[0], foot[1], foot[0] + 3, foot[1], 0.9, 0.7), BONE)
    # Near arm: drawing the string back.
    hand = nock
    elbow = (sh[0] - 3 - draw_k * 2, sh[1] + 2 - draw_k * 1)
    if draw_k < 0.2:
        elbow = (sh[0] + 2, sh[1] + 5)
        hand = (sh[0] + 6, sh[1] + 4) if not p["arrow"] else nock
    _bone(cv, (sh[0] + 1, sh[1] + 0.5), elbow, 1.0, BONE)
    _bone(cv, elbow, hand, 0.9, BONE)
    if rat > 0:
        for k in range(3):
            cv.put(cx - 10 - k * 2, hip[1] - 8 + k * 4, BONE[2])
    cv.outline(OUT)
    return cv.image()
