"""Frost wolf (hth-creature-boss-design, pixel-art-rules 50/51): a winter wolf with ice along its spine.

Standard enemy, 44 px long and 32 tall (one tile), facing right, light from
the top-left. One idea: a gaunt grey wolf whose hackles have frozen into a
ridge of ice shards. Dog construction (rules 50): high withers sloping to a
lower croup, deep chest, tucked belly, a bushy tail hanging clear of the
thigh with an iced tip; front legs are columns, hind legs zig-zag with the
hock kinked back; far legs a ramp step darker. A lowered head with a long
muzzle (1.2x the cranium), ears back, a gold eye and a snarl of teeth.
Eight colours: outline, three fur tones, two ice tones, eye, mouth.

All drawn by hand as text grids: the body (head, torso, tail), four leg
poses per leg pair (stand, reach, back, lift; far legs are the near ones a
step darker) and two lying drawings (rest and dead).
"""
from gridart.kit import Frame, Part

PALETTE = {
    "o": "#24223e",  # outline, nose, claws
    "D": "#5c6c98",  # fur shadow, far legs: cool blue-grey
    "F": "#a2b2cc",  # fur
    "L": "#e8eef2",  # fur light, teeth
    "I": "#8ee0f6",  # ice
    "i": "#3c86c4",  # ice deep
    "e": "#ffd860",  # eye
    "r": "#a8384e",  # mouth
}
GROUND = 72
RX, RY = 26, GROUND - 31  # rig origin (the body grid's top-left) in the frame

BODY = Part("""
............................................
...............I.....I........L..L..........
..............Ii...IIi.......LF.LFL.........
.............IIi..Iii...I....LFLLFFD........
.........I...Iii.IIiI..Ii...LLLFLLFFD.......
........IIi.IiiiIIiII.IIi..LLLLLLLLFFD......
.......IIiiIILLLIiLLLLIiLLLLLLLLLLLLFFF.....
.......IiL..LLLLLLLLLLLLLLLLLLLLFLLDeoFF....
....LLLLLLLLLLLLLLLLLLLLLLLLLLLFFLLLLFFFFFF.
..LLFFFLLFLLLLLLLLLLLLLLLLLLLLFFFLLLLLFFFFoo
.LFFFFDDLFFFFFFFFFFFFFFFFFFLLLFFFFLFFDDDDDo.
LFFFFDD.LFFFFFFFFFFFFFFFFFLLLLFFFFDDrLrLrL..
LFFFDD..LFFFFFFFFFFFFFFFFLLLLLLFFDDrrrrr....
LFFDD...LFFFFFFFFFFFFFFFLLLLLLLFDDDLrLr.....
LFFDD...DFFFFFFFFFFFFFFFLLLLLLLFDDDDD.......
FFDD....DFFFFFFFFFFFFFFFLLLLLLFFFD..........
FFDD....DDFFFFFFDDDFFFFFFLLLLLFFDL..........
FDD.....DDDFFDDD..DDDDFFFFLLLFFDLD..........
IFD......DDFFD........DFFFFLLFDDL...........
IiD......DDDD.........DFFFFLFDDD............
.Ii.........D...............................
..I.........................................
""")

FRONT = {
    "stand": (0, """
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFDD.
.LLFFFDD
.oLoLoLo
"""),
    "reach": (0, """
.LFFFD....
..LFFFD...
..LFFFD...
...LFFFD..
...LFFFD..
....LFFD..
....LFFFD.
.....LFFD.
.....LFFD.
.....LFFDD
.....LLFFDD
.....oLoLoo
"""),
    "back": (-2, """
...LFFFD..
...LFFFD..
...LFFD...
..LFFFD...
..LFFD....
.LFFFD....
.LFFD.....
LFFFD.....
LFFD......
LFFDD.....
LLFFDD....
oLoLoo....
"""),
    "lift": (0, """
.LFFFD..
.LFFFD..
.LFFFD..
.LFFFD..
..LFFD..
..LFFD..
.LFFDD..
LFFDD...
LFDD....
oLo.....
"""),
}
HIND = {
    "stand": (0, """
DDDDDD.
.DFFDD.
.DFFFD.
..LFFD.
..LFFD.
.LFFD..
LFFD...
LFFD...
.LFFD..
.LFFDD.
.LLFFDD
.oLoLoo
"""),
    "reach": (0, """
DDDDDD...
.DFFDD...
..DFFFD..
...LFFFD.
....LFFD.
....LFFD.
...LFFD..
...LFFD..
....LFFD.
....LFFDD
....LLFFDD
....oLoLoo
"""),
    "back": (-3, """
...DDDDDD
...DFFFD.
..LFFFD..
..LFFD...
.LFFD....
.LFFD....
LFFD.....
LFFD.....
LFFD.....
LFFDD....
LLFFDD...
oLoLoo...
"""),
    "lift": (0, """
DDDDDD.
.DFFDD.
..LFFFD
..LFFD.
.LFFD..
LFFD...
LFFD...
.LFD...
.oLo...
"""),
}
_FAR = {"L": "F", "F": "D"}
LEG_X = {"nh": 8, "fh": 15, "nf": 22, "ff": 29}
LEG_TOP = 20
LEGS = {}
for _set, _name in ((FRONT, "f"), (HIND, "h")):
    for _pose, (_dx, _txt) in _set.items():
        _p = Part(_txt)
        LEGS[("n" + _name, _pose)] = (_dx, _p)
        LEGS[("f" + _name, _pose)] = (_dx, _p.recolour(_FAR))


def _cropped(part, rows):
    """The part without its top rows (a leg folding up under a lowered body)."""
    p = Part.__new__(Part)
    p.h, p.w, p.anchor = part.h - rows, part.w, (0, 0)
    p.cells = [(x, y - rows, c) for x, y, c in part.cells if y >= rows]
    return p


REST = Part("""
............................L..L..........
.........I...I..I..........LF.LFL.........
........IiI.IiIIiI........LFLLFFD.........
.......IIiIIIiIIiiI......LLLLLLLFF........
.....LLLLLLLLLLLLLLLL...LLLLLLLLDeoF......
...LLLLFFFFFFFFFFFFLLLLLLLLLLLFFFFFFFFF...
..LLFFFFFFFFFFFFFFFFFLLLLLLLLLFFFFFFFFFoo.
.LLFFFDDFFFFFFFFFFFFFFLLLLLLLFFDDDDDDDo...
.LFFFDDDDFFFFFFFFFFFFFFLLLLLFFDLLLLD......
LFFFDDDDDDFFFFFFFFFFFFFFLLLFFD............
LFFDDDDDDDDDDDFFFFFFFFFFFLLLFFFFFFFFFFD...
IFDDDDDDDDDDDDDDDDDDDDFFFLLFFFFFFFFFFFFD..
.IiDDDDDDDDDDDDDDDDDDDDDLLLLFFFFFFFFFFFFD.
..IiiIDDDDDDDDDDDDDDDDDDDDDDoLoLoLoooLoLo.
""")
DEAD = Part("""
..........I....I......I.........................
.........IiI..IiI....IiI........................
.......LLIiLLLIiLLLLLIiLLLLLL.......LL..........
.....LLLLLLLLLLLLLLLLLLLLLLLLLLL...LFLL.........
...LLFFFFFFFFFFFFFFFFFFFFFFFLLLLLLLLLFFFF.......
..LFFFFFFFFFFFFFFFFFFFFFFFFFFLLLLLLLLLLDDLFFFF..
.LFFDDDFFFFFFFFFFFFFFFFFFFFFFFLLLLLLLLFFFFFFFFoo
LFFDDDDDFFFFFFFFFFFFFFFFFFFFFFFLLLLLFFFFFFFDDDDo
IFDDDDDDDFFFFFFFFFFFFDDDDDFFFFFFFFFFDDDDDDrrr...
IiDDD.DDDDDDDDDDDDDDDDDDDDDDDDDDDDDDDD....rr....
.Ii..LFFD..DDD.....LFFFD..DDD...................
......LFFD..DDD.....LFFFD..DDD..................
.......LFFFD.DDDD....LFFFFD.DDDD................
........oLoLo.oDoDo...oLoLoLo.oDoDo.............
""")

# walk: the near-front and far-hind legs move together, the other pair half
# a cycle later; the body rises a pixel while a pair is lifted
_CYCLE = ["reach", "reach", "stand", "stand", "back", "back", "lift", "lift"]


def stand(fr, dx=0, dy=0, legs=None, sink=0):
    """legs: pose per leg (nh, fh, nf, ff). dy moves the body (down +); when
    it is negative the wolf is in the air and the legs go up with it. sink
    folds the legs under a body lowered by that many rows."""
    legs = legs or {}
    top = RY + LEG_TOP + sink + min(dy, 0)

    def leg(k):
        ldx, p = LEGS[(k, legs.get(k, "stand"))]
        if sink:
            p = _cropped(p, sink)
        fr.put(p, RX + dx + LEG_X[k] + ldx, top)

    leg("fh")
    leg("ff")
    fr.put(BODY, RX + dx, RY + dy)
    leg("nh")
    leg("nf")
    return fr


def draw(anim, i):
    fr = Frame(96)
    if anim == "idle":
        stand(fr, dy=(0, 0, 1, 1)[i])
    elif anim == "walk":
        a, b = _CYCLE[i], _CYCLE[(i + 4) % 8]
        stand(fr, i // 2, 0, {"nf": a, "fh": a, "ff": b, "nh": b})
    elif anim == "windup":
        s = (1, 2, 3, 3, 3, 3)[i]
        stand(fr, -(i > 1) - (i % 2 if i > 1 else 0), s, sink=s)
    elif anim == "lunge":
        if i == 0:
            stand(fr, -1, 3, sink=3)
        elif i < 4:
            stand(fr, (3, 7, 9)[i - 1], (-3, -4, -2)[i - 1], {"nf": "reach", "ff": "reach", "nh": "back", "fh": "back"})
        else:
            stand(fr, (9, 8)[i - 4], (1, 0)[i - 4], {"nf": "stand", "ff": "back"} if i == 4 else None, sink=1 if i == 4 else 0)
    elif anim == "hurt":
        stand(fr, -(1, 2, 1)[i], (0, -1, 0)[i], {"nf": "lift"} if i == 1 else None)
    elif anim == "death":
        if i < 2:
            stand(fr, -1 - i, i, {"nf": "lift", "ff": "lift"}, sink=i)
        elif i < 4:
            stand(fr, -3, 3 + (i - 2), sink=3 + (i - 2))
        else:
            fr.put(DEAD, RX - 2, GROUND - DEAD.h + 1 - (1 if i == 4 else 0))
    elif anim == "rest":
        fr.put(REST, RX, GROUND - REST.h + 1 + (1 if i == 2 else 0))
    elif anim == "scratch":
        stand(fr, 0, i % 2, {"nh": "lift" if i % 2 == 0 else "reach"})
    elif anim == "stretch":
        s = (0, 2, 3, 1)[i]
        stand(fr, 0, s, sink=s)
    return fr.outline("o")
