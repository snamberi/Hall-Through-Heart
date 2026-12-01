"""The ghost: a hooded spirit of pale cold light, its robe fraying into
long tatters that trail behind it as it drifts. Its face is a hollow under
the hood with two cold eyes; thin arms end in long fingers. It rears back
with its hands raised and its mouth opening, then dives at you with a wail,
flickers when struck, and comes apart into rising wisps when it dies.
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, polygon, union

SIZE = 96
ROBE = ramp("eef6ff", "c8dcf0", "9ab4d4", "6e88b0", "4a5c84")
FAR = K.darker(ROBE, 0.82)
HOLLOW = C("10121e")
EYE = C("b8f4ff")
EYE_CORE = C("ffffff")
OUT = C("1c2440")
WISP = C("c8e4ff")


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, tail=0.0, flare=0.0, mouth=0.0, eye=1.0,
             near_hand=(9.0, 12.0), far_hand=(5.0, 13.0), fade=0.0, rise=0.0, streak=0)
    p.update(kw)
    return p


def _drift():
    out = []
    for i in range(8):
        a = i / 8 * math.tau
        out.append(pose(by=math.sin(a) * 1.5, tail=math.sin(a + 1.2) * 1.0, lean=0.8,
                        near_hand=(9 + math.sin(a) * 1.5, 12 + math.cos(a)), far_hand=(5 - math.sin(a), 13)))
    return out


ANIMS = {
    "idle": [pose(by=0), pose(by=-1, tail=0.4), pose(by=-1.5, tail=0.8), pose(by=-0.5, tail=0.3)],
    "walk": _drift(),
    "windup": [pose(lean=-k * 0.7, bx=-k * 0.6, by=-k * 0.5, flare=k * 0.2, mouth=k * 0.2,
                    near_hand=(8 + k * 1.2, 12 - k * 4.0), far_hand=(2 - k * 2.0, 12 - k * 3.6), tail=k * 0.3)
               for k in (0, 1, 2, 3, 3.6, 4)],
    "lunge": [pose(lean=2, bx=3, by=1, mouth=1.0, flare=0.6, near_hand=(16, 6), far_hand=(13, 8), tail=-1.5, streak=1),
              pose(lean=3, bx=6, by=2, mouth=1.0, flare=0.8, near_hand=(18, 9), far_hand=(15, 10), tail=-2.5, streak=2),
              pose(lean=3, bx=7, by=2, mouth=0.8, flare=0.6, near_hand=(17, 11), far_hand=(14, 12), tail=-2.5, streak=3),
              pose(lean=2, bx=5, by=1, mouth=0.5, flare=0.3, near_hand=(13, 12), far_hand=(10, 13), tail=-1.5),
              pose(lean=1, bx=2, mouth=0.2, near_hand=(10, 12), far_hand=(6, 13), tail=-0.5),
              pose()],
    "hurt": [pose(lean=-2, bx=-3, by=-1, eye=0.0, mouth=0.6, fade=0.35, near_hand=(4, 8), far_hand=(2, 9), tail=1.5),
             pose(lean=-1, bx=-2, eye=0.0, mouth=0.3, fade=0.15, near_hand=(6, 10), far_hand=(3, 11), tail=0.8),
             pose(bx=-1)],
    "death": [pose(lean=-2, bx=-1, eye=0.0, mouth=1.0, near_hand=(4, 2), far_hand=(1, 3), flare=0.4),
              pose(lean=-2, by=-2, eye=0.0, mouth=1.0, near_hand=(3, -2), far_hand=(0, -1), flare=0.8, fade=0.15, rise=0.15),
              pose(lean=-1, by=-4, eye=0.0, mouth=0.8, near_hand=(3, -4), far_hand=(0, -3), flare=1.0, fade=0.3, rise=0.3),
              pose(by=-6, eye=0.0, mouth=0.6, near_hand=(4, -4), far_hand=(1, -3), flare=1.0, fade=0.45, rise=0.45),
              pose(by=-8, eye=0.0, mouth=0.4, flare=1.0, fade=0.6, rise=0.6),
              pose(by=-10, eye=0.0, flare=1.0, fade=0.75, rise=0.75),
              pose(by=-12, eye=0.0, flare=1.0, fade=0.9, rise=0.9),
              pose(by=-14, eye=0.0, fade=1.0, rise=1.0)],
    "rest": [pose(by=5, tail=1, near_hand=(7, 14), far_hand=(4, 14), eye=0.6), pose(by=5.5, tail=1.2, near_hand=(7, 14), far_hand=(4, 14), eye=0.6),
             pose(by=6, tail=1.4, near_hand=(7, 14), far_hand=(4, 14), eye=0.3), pose(by=5.5, tail=1.2, near_hand=(7, 14), far_hand=(4, 14), eye=0.6)],
    "scratch": [pose(lean=1), pose(lean=-1, by=-1), pose(lean=1.5, by=-0.5), pose(lean=0)],
    "stretch": [pose(), pose(flare=0.5, near_hand=(12, 2), far_hand=(-4, 2)), pose(flare=1.0, by=-2, near_hand=(14, -2), far_hand=(-6, -2), mouth=0.6),
                pose(flare=0.3)],
}


def _tatters(cx, top, width, length, sway, seed):
    """The robe's hem torn into long tongues that trail behind."""
    shapes = []
    n = 5
    for k in range(n):
        t = (k + 0.5) / n
        x = cx - width / 2 + width * t
        reach = length * (0.7 + 0.3 * math.sin(k * 2.3 + seed))
        tip = (x - 6 - sway * (1 + t) - (1 - t) * 4, top + reach)
        shapes.append(polygon([(x - width / n * 0.65, top), (x + width / n * 0.65, top), tip]))
    return shapes


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    fade = p["fade"]
    cx = 46 + p["bx"]
    base = G - 22 + p["by"]
    lean = p["lean"]
    # A faint shadow far below, for it never touches the ground.
    if fade < 0.9:
        cv.shadow(cx + 2, 9 * (1 - fade), alpha=int(45 * (1 - fade)))
    hood = (cx + 4 + lean, base - 18 - p["flare"] * 1.5)
    shoulder = (cx + 2 + lean * 0.6, base - 10)
    hem_top = base - 1
    # Far arm, behind the robe.
    s = (shoulder[0] - 4, shoulder[1] + 1)
    hand = (s[0] + p["far_hand"][0], s[1] + p["far_hand"][1])
    elbow = K.ik(s, hand, 7, 7, 1)
    cv.paint(union(capsule(s[0], s[1], elbow[0], elbow[1], 2.0, 1.4), capsule(elbow[0], elbow[1], hand[0], hand[1], 1.4, 1.0)), FAR)
    _fingers(cv, elbow, hand, FAR)
    # The robe: narrow at the shoulders, belling out, then torn tatters.
    width = 22 + p["flare"] * 6
    robe = union(
        ellipse(shoulder[0], shoulder[1] + 2, 8 + p["flare"], 6),
        polygon([(shoulder[0] - 8, shoulder[1] + 1), (shoulder[0] + 8, shoulder[1] + 1),
                 (cx + width / 2 - lean, hem_top), (cx - width / 2 - lean, hem_top)], nx=-0.15),
        ellipse(cx - lean, hem_top - 3, width / 2, 6),
    )
    cv.paint(robe, ROBE)
    cv.body = robe[0].copy()
    for t_shape in _tatters(cx - lean, hem_top - 2, width, 17 + p["tail"] * 2, p["tail"] + max(0.0, lean) * 0.6, 1.0):
        cv.paint(t_shape, ROBE, bands=(0.7, 0.4, 0.05, -0.4))
    # Folds of the robe: long darker lines falling from the shoulders.
    for k, dx in enumerate((-5, 0, 5)):
        a = (shoulder[0] + dx * 0.6, shoulder[1] + 4)
        b = (cx + dx * 1.4 - lean - 2, hem_top + 6)
        for j in range(12):
            t = j / 11
            x, y = K.lerp(a[0], b[0], t), K.lerp(a[1], b[1], t)
            xi, yi = int(x), int(y)
            if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] >= 0:
                cv.rgba[yi, xi] = ROBE[3] if k != 0 else ROBE[2]
    # The hood, its opening a hollow facing forward.
    cv.paint(union(ellipse(hood[0], hood[1], 7.5, 8), polygon([(hood[0] - 6, hood[1] - 2), (hood[0] - 11, hood[1] - 5),
                                                                 (hood[0] - 5, hood[1] + 5)])), ROBE)
    face = ellipse(hood[0] + 2.5, hood[1] + 1, 4.2, 5.2)[0]
    cv.flat(face, HOLLOW)
    if p["eye"] > 0.2:
        for ex in (hood[0] + 1.5, hood[0] + 4.5):
            cv.put(ex, hood[1] - 0.5, EYE, glow=True)
            if p["eye"] > 0.7:
                cv.put(ex, hood[1] + 0.5, EYE_CORE if ex > hood[0] + 2 else EYE, glow=True)
    if p["mouth"] > 0.1:
        h = 1 + p["mouth"] * 2.5
        m = ellipse(hood[0] + 3, hood[1] + 4, 1.4, h / 2 + 0.3)[0]
        cv.flat(m, C("000004"))
    # Near arm over the robe, with its long fingers.
    s = (shoulder[0] + 1, shoulder[1] + 1)
    hand = (s[0] + p["near_hand"][0], s[1] + p["near_hand"][1])
    elbow = K.ik(s, hand, 7.5, 7.5, 1 if p["near_hand"][0] >= 0 else -1)
    cv.paint(union(capsule(s[0], s[1], elbow[0], elbow[1], 2.2, 1.5), capsule(elbow[0], elbow[1], hand[0], hand[1], 1.5, 1.1)), ROBE,
             seam=ROBE[4], only=cv.body)
    _fingers(cv, elbow, hand, ROBE)
    # The wail of a dive: streaks of cold light trailing behind.
    if p["streak"]:
        for k in range(4):
            y = base - 14 + k * 5
            length = 6 + p["streak"] * 3 + (k % 2) * 3
            x0 = cx - 14 - k * 2
            for j in range(length):
                xi, yi = int(x0 - j), int(y + j * 0.15)
                if 0 <= xi < K.F and 0 <= yi < K.F and cv.layer[yi, xi] < 0:
                    cv.put(xi, yi, WISP[:3] + (int(200 * (1 - j / length)),))
    cv.outline(OUT)
    # Rising wisps as it comes apart, the body thinning away.
    img = cv.rgba
    if fade > 0:
        import numpy as np
        rng = np.random.default_rng(7)
        noise = rng.random((K.F, K.F))
        gone = noise < fade * 1.1 - (K.YY - (base - 30)) / 80.0 * fade
        img[gone & (img[:, :, 3] > 0)] = 0
        alpha = img[:, :, 3].astype(float) * (1 - 0.5 * fade)
        img[:, :, 3] = alpha.astype("uint8")
    if p["rise"] > 0:
        for k in range(7):
            x = cx - 10 + k * 4 + math.sin(k * 1.7) * 2
            y = base - 6 - p["rise"] * 26 - (k % 3) * 5
            for j in range(4):
                cv.put(x + math.sin(j + k) * 0.8, y + j, WISP[:3] + (int(220 * (1 - j / 4) * (1.1 - p["rise"])),))
    return cv.image()


def _fingers(cv, elbow, hand, tones):
    ang = math.atan2(hand[1] - elbow[1], hand[0] - elbow[0])
    for k in (-1, 0, 1):
        a = ang + k * 0.4
        for j in range(1, 5):
            cv.put(hand[0] + math.cos(a) * j, hand[1] + math.sin(a) * j, tones[1] if j < 3 else tones[2])
