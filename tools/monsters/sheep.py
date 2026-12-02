"""The sheep: a round cloud of wool on thin dark legs, a dark face with
small floppy ears and a tuft of wool on its brow. The fleece is built from
separate clumps, each a small sphere lit from the upper left, so it reads
as bumpy wool rather than a flat blob with a texture. It grazes, bleats
and trots; it does not fight, but butts when cornered; it lies down to
chew; struck, its fleece puffs and it shies away; it dies keeling over
onto its side.

Drawn for the game by this routine (the user's reference sheet guided
its look; nothing is copied from it).
"""
import math

import monster_kit as K
from monster_kit import C, ramp, ellipse, capsule, union

SIZE = 96
WOOL = ramp("fffdf6", "f2eadb", "dcd0ba", "b8aa90", "857a66")
# One dark ramp for face and legs; the far side reuses its darker tones
# rather than new colours (colour budget: 24 for a creature).
FACE = ramp("7a6a62", "5a4a44", "403432", "2e2422", "1c1614")
LEG = FACE
LEG_FAR = FACE[1:] + FACE[-1:]
WOOL_FAR = WOOL[1:] + WOOL[-1:]
HOOF = FACE[4]
EAR_IN = C("b07a76")
EYE = C("0c0a10")
SHINE = C("f4ece4")
OUT = C("0c0a10")

# Fleece clumps about the body's middle: (x, y, radius) as shares of the
# body's half-length and half-height; drawn back to front.
CLUMPS = [(-0.85, -0.2, 0.36), (-0.6, -0.72, 0.38), (-0.2, -0.9, 0.42), (0.25, -0.88, 0.4), (0.62, -0.62, 0.38),
          (0.86, -0.12, 0.34), (-0.78, 0.4, 0.36), (-0.35, 0.62, 0.4), (0.12, 0.66, 0.4), (0.55, 0.5, 0.38),
          (-0.4, -0.18, 0.46), (0.2, -0.1, 0.48), (0.55, 0.05, 0.4), (-0.1, 0.25, 0.44)]


def pose(**kw):
    p = dict(bx=0.0, by=0.0, lean=0.0, head=(0.0, 0.0), legs=((0, 0), (0, 0), (0, 0), (0, 0)), lie=0.0, fall=0.0,
             puff=0.0, eye=1.0, mouth=0.0, tail=0.0)
    p.update(kw)
    return p


def _walk():
    out = []
    for k in range(8):
        a = k / 8 * math.tau
        step = lambda ph: (math.sin(a + ph) * 3.2, max(0.0, math.cos(a + ph)) * 2.2)
        # Diagonal pairs move together: near front with far back.
        out.append(pose(by=-abs(math.sin(a)) * 0.9, head=(0.4 * math.sin(a), 0.6 * abs(math.sin(a))), tail=math.sin(a),
                        legs=(step(0), step(math.pi), step(math.pi), step(0))))
    return out


ANIMS = {
    "idle": [pose(by=b, head=(0, h), tail=t) for b, h, t in ((0, 0, 0), (0.4, 0.4, 0.5), (0.6, 0.6, 1), (0.3, 0.2, 0.4))],
    "walk": _walk(),
    "windup": [pose(bx=-k * 0.5, head=(-0.3 * k, 0.7 * k), lean=-0.2 * k) for k in range(6)],
    "lunge": [pose(bx=2, head=(2.5, 2.5)), pose(bx=5, head=(4, 2)), pose(bx=6, head=(4.5, 1.5)), pose(bx=4, head=(3, 1)),
              pose(bx=2, head=(1, 0.5)), pose(bx=0.5)],
    "hurt": [pose(bx=-3, puff=1.0, head=(-1, -2), eye=0.0, mouth=1.0), pose(bx=-2, puff=0.6, head=(-0.5, -1), mouth=1.0), pose(bx=-1, puff=0.2)],
    "death": [pose(bx=-2, puff=0.8, head=(-1, -2), eye=0.0, mouth=1.0), pose(lie=0.35, eye=0.0, head=(0, 2)), pose(lie=0.7, eye=0.0, head=(0, 3)),
              pose(lie=1.0, fall=0.3, eye=0.0), pose(lie=1.0, fall=0.65, eye=0.0), pose(lie=1.0, fall=0.9, eye=0.0),
              pose(lie=1.0, fall=1.0, eye=0.0), pose(lie=1.0, fall=1.0, eye=0.0)],
    "rest": [pose(lie=1.0, by=b, eye=0.35, head=(0, 1 + b)) for b in (0, 0.4, 0.6, 0.3)],
    # Its fidget: grazing, head down to the grass and chewing.
    "scratch": [pose(head=(1.0, 6.0), mouth=m, legs=((0, 0), (0.5, 0), (0, 0), (0.5, 0))) for m in (0, 1, 0, 1)],
    "stretch": [pose(), pose(head=(1.5, -1.5), lean=0.6, mouth=1.0), pose(head=(2, -2), lean=0.8, mouth=1.0), pose()],
}


def _leg(cv, top, foot, far, front):
    tones = LEG_FAR if far else LEG
    knee = (top[0] + (foot[0] - top[0]) * 0.5 + (0.8 if front else -0.8), top[1] + (foot[1] - top[1]) * 0.55)
    cv.paint(union(capsule(top[0], top[1], knee[0], knee[1], 2.0, 1.5), capsule(knee[0], knee[1], foot[0], foot[1], 1.5, 1.3)), tones)
    cv.paint(ellipse(foot[0] + 0.4, foot[1] - 0.6, 1.8, 1.2), [HOOF] * 5)


def _fleece(cv, cx, cy, hx, hy, tones, puff, wobble):
    """The body as clumps of wool, each lit on its own."""
    base = ellipse(cx, cy, hx * 0.95, hy * 0.9)
    cv.paint(base, tones, bands=(0.95, 0.7, 0.3, -0.1))
    for k, (u, v, r) in enumerate(CLUMPS):
        jitter = math.sin(k * 2.3 + wobble) * 0.25
        rad = (r + 0.06 * puff) * min(hx, hy) * 1.25 + jitter
        cv.paint(ellipse(cx + u * hx * (1 + 0.08 * puff), cy + v * hy * (1 + 0.1 * puff), rad, rad * 0.92), tones,
                 bands=(0.82, 0.5, 0.1, -0.35))


def draw(p):
    cv = K.Canvas()
    G = K.GROUND
    fall = p["fall"]
    lie = p["lie"]
    cx = 44 + p["bx"]
    hx, hy = 14.0, 8.5
    cy = G - 15 + p["by"] + lie * 5.5 + fall * 3.0
    cv.shadow(cx + 2, 16 + fall * 3, alpha=70)
    legs = p["legs"]
    hip, shoulder = cx - 8, cx + 8
    if fall < 0.5:
        # Far legs first (darker), then the body, then the near legs.
        reach = 11.0 * (1 - lie * 0.75)
        for (dx, lift), (x, front) in zip((legs[0], legs[1]), ((hip + 1.5, False), (shoulder + 1.5, True))):
            if lie < 0.95:
                _leg(cv, (x, cy + 4), (x + dx, min(G - lift, cy + 4 + reach)), True, front)
    # The tail, a puff of wool behind.
    cv.paint(ellipse(cx - hx - 1.5, cy - 3 + p["tail"] * 0.6, 3.4, 3.0), WOOL_FAR)
    if fall >= 0.5:
        # Keeled over: legs stick out stiff from the belly toward us.
        for k, x in enumerate((hip - 1, hip + 3, shoulder - 2, shoulder + 2)):
            far = k % 2 == 0
            tip = (x + (2 if k > 1 else -2), cy + 9 + fall * 3)
            cv.paint(capsule(x, cy + 3, tip[0], tip[1], 1.7, 1.3), LEG_FAR if far else LEG)
            cv.paint(ellipse(tip[0], tip[1] + 0.5, 1.6, 1.2), [HOOF] * 5)
    _fleece(cv, cx, cy - fall * 1.0, hx, hy * (1 - fall * 0.12), WOOL, p["puff"], p["bx"] * 0.3)
    if fall < 0.5:
        reach = 11.0 * (1 - lie * 0.75)
        for (dx, lift), (x, front) in zip((legs[2], legs[3]), ((hip - 1.5, False), (shoulder - 0.5, True))):
            if lie < 0.95:
                _leg(cv, (x, cy + 5), (x + dx, min(G - lift, cy + 5 + reach)), False, front)
            else:
                # Lying: the near legs folded under, just the knees showing.
                cv.paint(ellipse(x + 1, G - 2.2, 2.6, 1.6), LEG)
    # The head: a dark face, snout down and forward, floppy ears, a tuft.
    hdx, hdy = p["head"]
    if fall >= 0.5:
        head = (cx + hx + 3, G - 6.5)
    else:
        head = (cx + hx + 4 + hdx + p["lean"], cy - 4 + hdy)
    ear = (head[0] - 2.5, head[1] - 3.2)
    cv.paint(union(ellipse(ear[0] - 2.2, ear[1] + 0.6, 2.8, 1.3)), FACE[1:] + FACE[-1:])
    face = union(ellipse(head[0], head[1], 4.2, 4.8), ellipse(head[0] + 2.4, head[1] + 3.0, 3.0, 2.6))
    cv.paint(face, FACE)
    cv.paint(ellipse(ear[0] + 3.8, ear[1] + 0.4, 2.6, 1.3), FACE)
    cv.put(ear[0] + 4.6, ear[1] + 0.5, EAR_IN)
    # The tuft of wool on its brow.
    for dx, dy, r in ((-1.6, -4.2, 2.4), (0.8, -4.6, 2.2), (-3.2, -2.8, 1.9)):
        cv.paint(ellipse(head[0] + dx, head[1] + dy, r, r * 0.9), WOOL)
    # Eye (or shut), nostril, mouth.
    ex, ey = head[0] + 1.6, head[1] - 0.6
    if p["eye"] > 0.5:
        cv.put(ex, ey, EYE)
        cv.put(ex, ey - 1, SHINE)
    elif p["eye"] > 0.2:
        cv.line((ex - 0.6, ey), (ex + 0.8, ey), EYE)
    else:
        cv.line((ex - 0.8, ey - 0.5), (ex + 0.8, ey + 0.5), EYE)
    cv.put(head[0] + 4.4, head[1] + 2.4, EYE)
    if p["mouth"] > 0.5:
        cv.line((head[0] + 2.2, head[1] + 4.6), (head[0] + 4.2, head[1] + 4.4), C("6a3a3a"))
    cv.outline(OUT)
    return cv.image()
