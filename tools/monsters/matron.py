"""The matron of Saint Lull's: a tall, too-thin woman in a long black
dress with a starched white apron and bonnet, a ring of iron keys at her
waist, a pale narrow face with a fixed small smile and eyes always shut.
She glides more than walks, the hem sweeping. She carries a long brass
warming pan, lifts it high over her head and brings it down in a slam
that rings; struck, she stiffens; she dies folding down into a pool of
black skirts, the keys spilling out across the floor.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
DRESS = ramp("4a4656", "36323e", "26222c", "1a1820", "100e14")
APRON = ramp("fbf8f0", "e4dfd2", "c4bdac", "9a9282", "6e675a")
SKIN = ramp("f0e4dc", "d8c8bc", "b4a296", "8a786e", "5e504a")
BRASS = ramp("ffe8a0", "e8c060", "b8902c", "86641c", "5a4010")
WOOD = ramp("6a4a30", "4e3420", "362414", "24180c", "160e08")
IRON = ramp("9aa0a8", "767c86", "565a64", "3c4048", "26282e")
LIPS = C("8a3a44")
OUT = C("0c0a0e")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, sway=0.0, pan=0.0, ring=0.0, stiff=0.0, fold=0.0, head=0.0, keys=0.0, smile=1.0)
    p.update(kw)
    return p


ANIMS = {
    "idle": [pose(sway=s, head=h) for s, h in ((0, 0), (0.4, 0.3), (0.8, 0.6), (0.4, 0.3))],
    "walk": [pose(sway=math.sin(k / 8 * math.tau) * 1.2, by=-0.3 * (k % 2), lean=0.5, keys=math.sin(k / 8 * math.tau)) for k in range(8)],
    "windup": [pose(pan=k / 5, lean=-k * 0.35, head=-k * 0.2) for k in range(6)],
    "lunge": [pose(pan=1.2, lean=0.5), pose(pan=1.6, lean=2.5, bx=2), pose(pan=2.0, lean=3.5, bx=3, ring=1.0), pose(pan=2.0, lean=3, bx=3, ring=0.6),
              pose(pan=1.4, lean=1.5, bx=1), pose()],
    "hurt": [pose(stiff=1.0, bx=-3, lean=-2, smile=0.0), pose(stiff=0.5, bx=-2, lean=-1), pose(stiff=0.1, bx=-1)],
    "death": [pose(stiff=1.0, lean=-2, smile=0.0), pose(fold=0.15, smile=0.0), pose(fold=0.3, smile=0.0), pose(fold=0.5, smile=0.0, keys=1),
              pose(fold=0.7, smile=0.0, keys=2), pose(fold=0.9, smile=0.0, keys=3), pose(fold=1.0, smile=0.0, keys=3), pose(fold=1.0, smile=0.0, keys=3)],
    "rest": [pose(by=1, head=1.5), pose(by=1, head=1.7), pose(by=1, head=1.9), pose(by=1, head=1.7)],
    "scratch": [pose(head=-1.5), pose(head=1.5), pose(head=-1.5), pose()],
    "stretch": [pose(), pose(pan=0.5), pose(pan=0.8, lean=-1), pose()],
}


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    cx = 42 + p["bx"]
    fold = p["fold"]
    cv.shadow(cx + 2, 12 + fold * 6, alpha=65)
    lean = p["lean"] - p["stiff"] * 1.5
    tall = 40 * (1 - fold * 0.75)
    waist = (cx + lean * 0.4, G - tall * 0.5)
    sh = (cx + 1 + lean, G - tall * 0.78 + p["by"])
    head = (sh[0] + 2 + p["head"] * 0.3, sh[1] - 6 + fold * 2)
    sway = p["sway"]
    # The warming pan: a long dark handle and a round lidded brass pan.
    pan = p["pan"]
    if fold < 0.4:
        # 0: held upright before her; 1: raised back over her head; 2: slammed
        # down in front.
        if pan <= 1:
            grip = (K.lerp(sh[0] + 6, sh[0] + 1, pan), K.lerp(sh[1] + 9, sh[1] - 4, pan))
            ang = math.radians(K.lerp(-80, -160, pan))
        else:
            t = pan - 1
            grip = (K.lerp(sh[0] + 1, sh[0] + 9, t), K.lerp(sh[1] - 4, sh[1] + 7, t))
            ang = math.radians(K.lerp(-160, 55, t))
        end = (grip[0] + math.cos(ang) * 18, grip[1] + math.sin(ang) * 18)
        tail = (grip[0] - math.cos(ang) * 3, grip[1] - math.sin(ang) * 3)
        cv.paint(capsule(tail[0], tail[1], end[0], end[1], 0.9, 0.9), WOOD)
        cv.paint(ellipse(end[0] + math.cos(ang) * 4, end[1] + math.sin(ang) * 4, 5, 5), BRASS)
        cv.paint(ellipse(end[0] + math.cos(ang) * 4 - 1, end[1] + math.sin(ang) * 4 - 1, 2.8, 2.8), [BRASS[0], BRASS[0], BRASS[1], BRASS[1], BRASS[2]])
        for k in range(5):
            a = k / 5 * math.tau
            cv.put(end[0] + math.cos(ang) * 4 + math.cos(a) * 2.5, end[1] + math.sin(ang) * 4 + math.sin(a) * 2.5, BRASS[3])
        if p["ring"]:
            c0 = (end[0] + math.cos(ang) * 4, end[1] + math.sin(ang) * 4)
            for k in range(3):
                r = 7 + k * 3 + p["ring"] * 2
                for j in range(-4, 5):
                    a = -math.pi / 2 + j * 0.3
                    cv.put(c0[0] + math.cos(a) * r, c0[1] + math.sin(a) * r * 0.5, C("fff4c0")[:3] + (200 - k * 50,), glow=True)
    # The dress: a narrow bodice and a long skirt sweeping the floor.
    hem_w = 11 + fold * 6
    skirt_pts = [(waist[0] - 5, waist[1]), (waist[0] + 5, waist[1])]
    for k in range(9):
        t = k / 8
        x = K.lerp(cx + hem_w + sway, cx - hem_w - 2 + sway, t)
        skirt_pts.append((x, G - 1 + (1 if k % 2 else 0)))
    skirt = polygon(skirt_pts, nx=-0.2)
    bod = union(capsule(waist[0], waist[1], sh[0], sh[1] + 2, 4, 4.5), ellipse(sh[0], sh[1] + 1, 5.5, 3))
    cv.paint(union(skirt, bod), DRESS, bands=(0.85, 0.55, 0.15, -0.35))
    cv.body = cv.layer >= 0
    for k, dx in enumerate((-6, -2, 3)):
        cv.line((waist[0] + dx * 0.4, waist[1] + 2), (cx + dx * 1.5 + sway, G - 2), DRESS[3] if k != 1 else DRESS[2])
    # The apron, starched white, with its bib and ties.
    apron = polygon([(waist[0] - 3, waist[1]), (waist[0] + 5, waist[1]), (cx + 8 + sway, G - 4), (cx - 2 + sway, G - 4)], nx=-0.1)
    cv.paint(apron, APRON, bands=(0.85, 0.5, 0.1, -0.4))
    cv.paint(polygon([(sh[0] - 1, sh[1] + 3), (sh[0] + 4, sh[1] + 3), (waist[0] + 4, waist[1]), (waist[0] - 1, waist[1])]), APRON)
    cv.line((waist[0] - 5, waist[1]), (waist[0] + 5, waist[1]), APRON[2])
    # The ring of keys at her waist.
    kr = (waist[0] - 4, waist[1] + 3)
    if fold < 0.5:
        cv.paint(ellipse(kr[0], kr[1], 2, 2), IRON)
        cv.flat(ellipse(kr[0], kr[1], 1, 1)[0], DRESS[2])
        for k in range(3):
            a = math.radians(70 + k * 25 + p["keys"] * 15)
            cv.line((kr[0], kr[1] + 1), (kr[0] + math.cos(a) * 5, kr[1] + math.sin(a) * 5), IRON[1])
    else:
        for k in range(int(p["keys"])):
            x = cx - 12 + k * 9
            cv.paint(ellipse(x, G - 1, 1.5, 1), IRON)
            cv.line((x + 1, G - 1), (x + 5, G - 2), IRON[1])
    # Her long thin arms: the far one stiff at her side, the near on the pan.
    if fold < 0.5:
        far_h = (sh[0] - 2, sh[1] + 13)
        cv.paint(capsule(sh[0] - 3, sh[1] + 1, far_h[0], far_h[1], 1.6, 1.3), DRESS)
        cv.paint(ellipse(far_h[0], far_h[1] + 1, 1.3, 1.6), SKIN)
        if pan > 0.05 or True:
            grip_hand = grip
            el = K.ik((sh[0] + 2, sh[1] + 1), grip_hand, 7, 7, 1 if grip_hand[1] > sh[1] else -1)
            cv.paint(union(capsule(sh[0] + 2, sh[1] + 1, el[0], el[1], 1.7, 1.5), capsule(el[0], el[1], grip_hand[0], grip_hand[1], 1.5, 1.3)), DRESS, seam=DRESS[4], only=cv.body)
            cv.paint(ellipse(grip_hand[0], grip_hand[1], 1.4, 1.4), SKIN)
            cv.put(grip_hand[0] + 1.5, grip_hand[1] + 1, SKIN[2])
    # The head: a long pale face, closed eyes, a fixed small smile, bonnet.
    hd = union(ellipse(head[0], head[1], 3.6, 4.8), ellipse(head[0] + 1.5, head[1] + 2, 2.4, 2.6))
    cv.paint(hd, SKIN)
    cv.paint(polygon([(head[0] - 5, head[1] + 2), (head[0] - 4.5, head[1] - 4), (head[0] - 1, head[1] - 6.5), (head[0] + 4, head[1] - 5.5),
                      (head[0] + 5, head[1] - 3), (head[0] + 1, head[1] - 3), (head[0] - 2, head[1] - 1), (head[0] - 2.5, head[1] + 4)], nx=-0.3, ny=-0.5), APRON)
    cv.line((head[0] - 4, head[1] + 3), (head[0] + 2, head[1] + 6), APRON[2])
    for dx in (1.0, 3.2):
        cv.line((head[0] + dx - 0.8, head[1] - 0.3), (head[0] + dx + 0.8, head[1] - 0.3), SKIN[4])
    if p["smile"] > 0.5:
        cv.line((head[0] + 1.5, head[1] + 3.2), (head[0] + 3.8, head[1] + 2.8), LIPS)
        cv.put(head[0] + 1.2, head[1] + 2.8, LIPS)
    else:
        cv.flat(ellipse(head[0] + 2.8, head[1] + 3.2, 1, 1.2)[0], C("2a0a10"))
    cv.outline(OUT)
    return cv.image()
