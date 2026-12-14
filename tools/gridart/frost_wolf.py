"""Frost wolf (hth-creature-boss-design): a gaunt winter wolf with ice along its spine.

Standard enemy, about 34 px long, facing right, light from the top-left. The
body and gait are the quadruped templates of pixel-art-rules (quad-dog-29 and
gait-*, MIT, with-pebbly/aseprite-ai-artist), flipped to face right and
recoloured (see _wolf_templates.py); on top sit this wolf's own parts: a ridge
of ice shards along the spine, a jagged ruff at the neck, a bushy tail and a
snarl. Eight colours: outline, three fur tones, two ice tones, eye, mouth.
"""
import numpy as np

from gridart._wolf_templates import TEMPLATES
from gridart.kit import EMPTY, Frame, Part

PALETTE = {
    "o": "#24223e",  # outline, nose
    "D": "#5c6c98",  # fur shadow, far legs: cool blue-grey
    "F": "#a2b2cc",  # fur
    "L": "#e8eef2",  # fur light, teeth
    "I": "#8ee0f6",  # ice
    "i": "#3c86c4",  # ice deep
    "e": "#ffd860",  # eye
    "r": "#a8384e",  # mouth
}
GROUND = 72
CX = 30  # frame x of the template's left edge
_MAP = {"O": EMPTY, "B": "F", "L": "L", "S": "D", "F": "D", "M": EMPTY, "N": "o", "E": "e", "J": "F"}


def _tpl(name):
    rows = TEMPLATES[name].strip("\n").split("\n")
    rows = ["".join(_MAP.get(c, c) for c in r) for r in rows]
    return rows


def _part(rows):
    p = Part("\n".join(r.replace(EMPTY, " ") if r.strip(EMPTY) else "." for r in rows))
    # Keep the grid's own coordinates (no indentation trimming).
    p.cells = [(x, y, c) for y, r in enumerate(rows) for x, c in enumerate(r) if c != EMPTY]
    p.w, p.h = max(len(r) for r in rows), len(rows)
    p.anchor = (0, p.h - 1)
    return p


BODY = {k: _part(_tpl(k)) for k in TEMPLATES}


SHARDS = {
    2: Part("""
I.
Ii
"""),
    3: Part("""
I..
Ii.
IIi
"""),
    4: Part("""
I...
.Ii.
.IIi
IIii
"""),
    5: Part("""
I...
Ii..
.Ii.
.IIi
IIii
"""),
}
for _h, _p in SHARDS.items():
    _p.anchor = (_p.w - 2, _p.h - 1)
RUFF = Part("""
LFL.F
FFFLF
.FDFD
.D.D.
""")
TAIL = Part("""
...FFL
..FFFF
.FFFD.
FFDD..
FD....
D.....
""", anchor=(5, 0))
TAIL_STREAM = Part("""
..LLLFF
LFFFFFF
.DDDDD.
""", anchor=(6, 1))
SNARL = Part("""
LrLr
.rr.
""", anchor=(3, 0))
DEAD = Part("""
...........................L.L....
.......LLLLLLLLLLLLLL.....LFLF....
....LLLFFFFFFFFFFFFFFLL..LFFFFF...
..LLFFFFFFFFFFFFFFFFFFFL.LFDDFFF..
.LFFFFFFFFFFFFFFFFFFFFFFLFFFFFFFFo
LFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFr.
FFFFFFFFFFFFFFFFFFFFFFFFFFFDDDDr..
DFFFFFFFFFDDDDDDDDDFFFFFFFD.......
.DDDDDDDDDDDDDDDDDDDDDDDDD........
DDDD..DDDD........DDDD..DDDD......
""", anchor=(0, 9))
DEAD_LEGS = Part(""".""")
REST = Part("""
...........................L.L...
..........................LFLFL..
.........................LFFFFFF.
.......LLLLLLLLLLLLLL...LFFeFFFFFo
....LLLFFFFFFFFFFFFFFLLLFFFFFFFFF.
...LFFFFFFFFFFFFFFFFFFFFFFFFDDD...
..LFFFFFFFFFFFFFFFFFFFFFFFFF......
.LFFFFFFFFFFFFFFFFFFFFFFFFFFF.....
LFFFFFFFFFFFFFFFFFFFFFFFFFFFF.....
DFFFFFFFFFFFFFFFFFFFFFFLLLLLLLLL..
DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD..
""", anchor=(0, 10))
SHARD_BITS = Part("""
I.....i...I
Ii.........
""", anchor=(0, 1))
BODY_CH = ("F", "L", "D")


def _find(fr, c):
    ys, xs = np.nonzero(fr.g == c)
    return (int(xs[0]), int(ys[0])) if len(xs) else None


def _top(fr, x):
    col = np.isin(fr.g[:, x], BODY_CH)
    ys = np.nonzero(col)[0]
    return int(ys[0]) if len(ys) else None


def _ridge(fr, eye, heights=(4, 5, 4, 3, 2)):
    for k, h in enumerate(heights):
        x = eye[0] - 7 - k * 3
        t = _top(fr, x)
        if t is not None:
            fr.put(SHARDS[h], x, t + 1)


def _dress(fr, eye, tail=TAIL, snarl=False):
    if eye is None:
        return
    fr.put(RUFF, eye[0] - 6, eye[1] + 3, under=True)
    # The tail hangs from the rump: the leftmost body column near the topline.
    ys, xs = np.nonzero(np.isin(fr.g, BODY_CH))
    x0 = int(xs.min())
    t = _top(fr, x0 + 1)
    fr.put(tail, x0 + 1, t + 1, under=True)
    _ridge(fr, eye)
    fr.px(eye[0], eye[1] - 1, "D")
    if snarl:
        nose = _find(fr, "o")
        if nose:
            fr.put(SNARL, nose[0] - 1, nose[1] + 1)


WALK = ["gait-walk-1", "gait-walk-2", "gait-walk-3", "gait-walk-4"]


def body(fr, name, x=0, dy=0, **kw):
    fr.put(BODY[name], CX + x, GROUND + dy)
    _dress(fr, _find(fr, "e"), **kw)
    return fr


def draw(anim, i):
    fr = Frame(96)
    if anim == "idle":
        body(fr, "quad-dog-29", 0, 0)
        if i in (1, 2):  # breathing: the back rises a pixel
            pass
    elif anim == "walk":
        body(fr, WALK[i % 4], i % 4 // 2, -(i % 2))
    elif anim == "windup":
        body(fr, "gait-gallop-gather", -min(i, 2), 0, snarl=i >= 1)
    elif anim == "lunge":
        name = "gait-gallop-extend" if i in (1, 2, 3) else "gait-gallop-gather"
        dx = (2, 6, 9, 10, 8, 5)[i]
        body(fr, name, dx, -(2 if i in (1, 2) else 0), tail=TAIL_STREAM if i in (1, 2, 3) else TAIL, snarl=True)
    elif anim == "hurt":
        body(fr, "quad-dog-29", -(1, 2, 1)[i], 0, snarl=True)
    elif anim == "death":
        if i < 2:
            body(fr, "gait-gallop-gather", -1 - i, i)
        else:
            fr.put(DEAD_LEGS, CX + 1, GROUND)
            fr.put(DEAD, CX, GROUND)
            for x, h in ((9, 3), (13, 2), (17, 3), (21, 2)):
                t = _top(fr, CX + x)
                if t is not None:
                    fr.put(SHARDS[h], CX + x, t + 1)
            if i >= 3:
                fr.put(SHARD_BITS, CX + 6, GROUND)
    elif anim == "rest":
        fr.put(REST, CX, GROUND - (1 if i == 2 else 0) * 0)
        fr.put(TAIL_STREAM, CX + 1, GROUND - 1, under=True)
        _ridge(fr, _find(fr, "e"), (3, 4, 3, 2, 2))
    elif anim == "scratch":
        body(fr, "quad-dog-29", 0, 0, snarl=i % 2 == 1)
    elif anim == "stretch":
        body(fr, "gait-gallop-gather" if i in (1, 2) else "quad-dog-29", 0, 0)
    return fr.outline("o")
