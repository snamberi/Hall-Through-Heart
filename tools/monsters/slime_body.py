"""The body the slimes share: a soft dome that sits flat on the ground,
squashes when it lands, stretches tall as it leaps, leans into a spit and
melts into a puddle when it dies. Lit from the upper left like everything
else, with a bright wet rim along its top.

A slime module gives a spec:
  mat       the body ramp
  r         half-width of the dome at rest (height is about r * 0.85)
  inside    callback(pic, body, p) for what shows in or on the body
  face      callback(pic, body, p) for eyes and mouth
  shot      callback(pic, x, y, k) for the gob it spits, k 0..1 along the way
  puddle    callback(pic, body, p) for what's left on the ground once melted

The body passed to callbacks is a dict: cx, cy (centre), rx, ry, top (y of
the crown), front (x of the front edge), base (y of the ground under it),
lean, mask (its pixels), p.
"""
import math

import monster_paint as P

G = P.GROUND


def pose(**kw):
    p = dict(bx=0.0, by=0.0, sq=0.0, lean=0.0, t=0.0, mouth=0.0, eye=1.0, melt=0.0, shot=-1.0, swell=0.0, wob=0.0, glow=0.0)
    p.update(kw)
    return p


def anims():
    hop = []
    # A hop: gather (squash), spring (tall, up), fly, land (squash), settle.
    for k, (by, sq, bx) in enumerate(((0, 0.35, 0), (0, 0.5, 0), (-3, -0.35, 1), (-6, -0.2, 2), (-6, 0.0, 3), (-3, 0.05, 4), (0, 0.45, 4), (0, 0.15, 4))):
        hop.append(pose(t=k / 8, by=by, sq=sq, bx=bx - 2))
    a = {
        "idle": [pose(t=k / 4, sq=math.sin(k / 4 * math.tau) * 0.08, wob=k / 4) for k in range(4)],
        "walk": hop,
        "windup": [pose(t=k / 6, sq=0.1 + k * 0.06, lean=-k * 0.5, swell=k / 5, mouth=min(1.0, k / 4), glow=k / 5) for k in range(6)],
        "lunge": [pose(t=0.0, sq=-0.25, lean=3.0, mouth=1.0, shot=0.0, glow=1.0), pose(t=0.2, sq=-0.1, lean=2.0, mouth=0.8, shot=0.25),
                  pose(t=0.4, sq=0.15, lean=0.5, mouth=0.4, shot=0.5), pose(t=0.6, sq=0.1, shot=0.75), pose(t=0.8, sq=0.05, shot=1.0),
                  pose(t=1.0)],
        "hurt": [pose(sq=0.45, bx=-2, eye=0.0, wob=0.3), pose(sq=-0.2, bx=-1, eye=0.0, wob=0.6), pose(sq=0.1)],
        "death": [pose(sq=0.3, eye=0.0), pose(sq=0.45, eye=0.0, melt=0.15), pose(melt=0.3, eye=0.0), pose(melt=0.45, eye=0.0),
                  pose(melt=0.6, eye=0.0), pose(melt=0.75, eye=0.0), pose(melt=0.9, eye=0.0), pose(melt=1.0, eye=0.0, t=0.5)],
        "rest": [pose(t=k / 4, sq=0.3 + math.sin(k / 4 * math.tau) * 0.05, eye=0.0, wob=k / 4) for k in range(4)],
        "scratch": [pose(lean=1.5, wob=0.25), pose(lean=-1.5, wob=0.5), pose(lean=1.5, wob=0.75), pose()],
        "stretch": [pose(sq=0.2), pose(sq=-0.35, by=0), pose(sq=-0.5, mouth=0.6), pose(sq=0.25)],
    }
    return a


def draw(spec, p):
    pic = P.Pic()
    mat, r = spec["mat"], spec["r"]
    melt = p["melt"]
    sq = p["sq"] * (1 - melt) + melt * 1.6
    rx = r * (1 + sq * 0.32) * (1 + p["swell"] * 0.08)
    ry = r * 0.85 * (1 - sq * 0.38) * (1 + p["swell"] * 0.1)
    ry = max(1.6, ry)
    cx = 46 + p["bx"]
    base = G + p["by"]
    cy = base - ry * 0.9
    lean = p["lean"]
    pic.shadow(cx, rx * (0.9 if p["by"] == 0 else 0.7), alpha=60)
    # The dome: a low wide mass, the crown leaning over it.
    body = pic.blob(cx, cy, rx, ry, mat, bias=0.1)
    crown_c = (cx + lean * 0.8 - rx * 0.05, cy - ry * 0.3)
    crown = pic.blob(crown_c[0], crown_c[1], rx * 0.72, ry * 0.72, mat, bias=0.15, sep=False)
    mask = body | crown
    if p["by"] == 0 and melt < 0.95:
        # Flat where it sits: a skirt of slime spread on the ground.
        foot = pic.blob(cx + lean * 0.2, base - 1.2, rx * 1.05, 2.0, mat, sep=False, lo=1, hi=2)
        mask = mask | foot
    b = dict(cx=cx, cy=cy, rx=rx, ry=ry, top=cy - ry * 1.0, front=cx + rx, base=base, lean=lean, mask=mask, p=p)
    if melt < 1.0:
        spec["inside"](pic, b, p)
        # The wet shine along its crown.
        hx, hy = crown_c[0] - rx * 0.35, crown_c[1] - ry * 0.45
        for k in range(3):
            pic.px(hx + k, hy - (1 if k == 1 else 0), mat.r[4])
        pic.px(hx - 1, hy + 1, mat.r[4])
        if melt < 0.6:
            spec["face"](pic, b, p)
    else:
        spec["puddle"](pic, b, p)
    if p["shot"] >= 0:
        k = p["shot"]
        x = cx + rx + 3 + k * 34
        y = cy - ry * 0.1 - math.sin(k * math.pi) * 6
        if x + 3 < P.F - 2:
            spec["shot"](pic, x, y, k)
    return pic.finish()
