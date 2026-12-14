"""Bog slime (hth-creature-boss-design): a swamp blob that swallowed a traveller.

Standard enemy, 40 px wide and 28 tall (within one tile), facing right, light
from the top-left. One idea: a murky dome of bog water with a skull and a
thigh bone sunk in it, bog mud settled at its bottom, and a wide grin of
teeth under two glaring eyes. Slime rule (pixel-art-rules 54, 23): specular,
base, reflected light on the side away from the specular, shadow, a coloured
outline; bubbles rise inside; drips hang under the rim. Eight colours:
outline, shadow, base, light, specular, reflected, bone, bog mud.

The neutral pose is drawn whole. Squash, stretch and melting are made from it
by dropping or repeating whole rows and columns that run through plain slime
(never through the face, skull or bone), so every pixel keeps its shape.
"""
from gridart.kit import Frame, Part

PALETTE = {"o": "#1a2a2e", "d": "#2c4a40", "m": "#4a7650", "L": "#86ac5c", "s": "#e2eeac", "R": "#6aa294", "w": "#e2d6ae", "b": "#5a4a2a"}
GROUND = 72
CX = 48

NEUTRAL = """
...............LLLLmm...................
............LLLLLLLLmmm.................
..........LLLLLsssLLLmmmm...............
........LLLLssLLLLLLLLmmmmm.............
.......LLLssLLLLLLLLLLmmmmmmm...........
......LLLLsLLLLLLLLLLmmmmmmmmm..........
.....LLLLLLLLLLLLLLLmmmmmmmmmmm.........
....LLLLLLLLLLLLLLLmmmmmmmmmmmmmm.......
...LLLLLLLLLLLLLLmmmmmmmmmmmmmmm........
...LLLLLLLLLLLLmmmmmmmmmmoommmmmmm......
..LLLLLLLLLLmmmmmmmmmmmmmmoomm.oomm.....
..LLLLLLLmmmmmmmmmmmmmmmmmsomm.osmmm....
.LLLLLLmmmmmmmmmmmmmmmmmmmmmmmmmmmmmm...
.LLLLmmmmmmsLmmmmmmmmmmmmmmmmmmmmmmmmm..
.LLLmmmmmmmLLmmmmmmmmmmmmmmmmmmmmmmmmmd.
LLLmmmmmmmmmmmmmmmmmmmmmowmmmwmmmmwmmmd.
LLmmmmmwwwwmmmmmmmmmmmmmoowoooowooowomdd
Lmmmmmwwwwwwmmmmmmmmmmmmmoooooooooooommd
mmmmmmwoowowmmmmmmmmmmmmmmowooowoooowmdd
mmmmmmwwwwwwmmmmmmmmmmmmmmmmwmmmmmwmmmdd
mmmmmmmLwLwmmmmmmsLmmmmmmmmmmmmmmmmmmRdd
dmmmmmmmmmmmmmmmmLLmmmmmmmmmmmmmmmmmRRdd
dmmmmmmmmmmmmmLLmmmmmmmLLmmmmmmmmmmRRmdd
ddmmmmbbmmmmmmLwwwwwwwwwLmmmmmbmmmmmmddd
.ddmmbbbbmmmmmLLmmmmmmmLLmmmbbbbmmmmddd.
..dddbbbbbmmmbbmmmmmmmbbbbbbbbbbbmdddd..
...ddddddddmddddddddmmddddddddmddddd....
.....ddd...ddd...dd...ddd...dd..........
"""
_ROWS = NEUTRAL.strip("\n").split("\n")
_W = max(len(r) for r in _ROWS)
_ROWS = [r.ljust(_W, ".") for r in _ROWS]


def _make(drop=(), dup=(), cdrop=(), cdup=(), swap=None):
    """A new grid from NEUTRAL: rows in drop are left out, rows in dup are
    doubled, and the same for columns; swap maps row index -> new row text."""
    rows = []
    for y, r in enumerate(_ROWS):
        r = (swap or {}).get(y, r)
        if y in drop:
            continue
        rows += [r] * (2 if y in dup else 1)
    out = []
    for r in rows:
        out.append("".join(c * (2 if x in cdup else 1) for x, c in enumerate(r) if x not in cdrop))
    p = Part("\n".join(out))
    p.anchor = (p.w // 2, p.h - 1)
    return p


# hurt: eyes squeezed shut, the grin torn open
_HURT = {
    10: "..LLLLLLLLLLmmmmmmmmmmmmmmoommmmoom.....",
    11: "..LLLLLLLmmmmmmmmmmmmmmmmmmoommmmoom....",
    17: "Lmmmmmwwwwwwmmmmmmmmmmmmoooooooooooooomd",
    18: "mmmmmmwoowowmmmmmmmmmmmmoooooooooooooodd",
    19: "mmmmmmwwwwwwmmmmmmmmmmmmmowooowoooowmmdd",
}
G = {
    "neutral": _make(),
    "squash": _make(drop=(6, 7, 12), cdup=(3, 13, 20)),
    "stretch": _make(dup=(6, 7, 12), cdrop=(13, 20)),
    "leap": _make(dup=(6, 12), cdrop=(13,)),
    "hurt": _make(drop=(7, 12), cdup=(13,), swap=_HURT),
    "melt1": _make(drop=(4, 5, 6, 7, 8, 12, 13), cdup=(3, 13, 20)),
}
# the last of it is drawn by hand: a flattening dome, then a puddle with the
# skull and bone left in it
G["melt2"] = Part("""
........................................
.........LLLLLLLLLLLLmmm................
......LLLsLLLLLLmmmmmmmmmmmm............
....LLLLLLLLLmmmmmmmmmmmmmmmmoommoo.....
..LLLLLLmmmmmmmmmmmmmmmmmmmmmmoowooo....
.LLLLmwwwwmmmmmmmmmmmmmmmmmmmmmmmmmmmd..
LLmmmwoowommmmLsLmmmmwwmmmmwwmmmmmRRmdd.
mmmmmwwwwwmmmmmLmmmmmwwwwwwwwmmmmRRmmdd.
dmmmmmwbwmmmmmmmmmmmmwwmmmmwwmmmmmmmddd.
.dddmmmmmmmmmmmmmmmmmmmmmmmmmmmmmmdddd..
...dddddddddmddddddddddmmddddddddddd....
""")
G["melt3"] = Part("""
.........LLLLLLLmmmmmmmmmm.................
....LLLLLLLLmmmmmmmmmmmmmmmmmmmm...........
.LLLLmwwwwmmmmmmmmmmmmmmmmmwwmmmmwwmmmmd...
LLmmmwoowommmmmmmLmmmmmmmmmwwwwwwwwmmmRRdd.
dmmmmmwwwwmmmmmmmmmmmmmmmmmmmmmmmmmmmmmddd.
.ddddddddddddddddmmmdddddddddddddddddddd...
""")
for _k in ("melt2", "melt3"):
    G[_k].anchor = (G[_k].w // 2, G[_k].h - 1)


# (pose, dx, lift) per frame; lift raises the slime off the ground.
ANIM = {
    "idle": [("neutral", 0, 0), ("neutral", 0, 0), ("squash", 0, 0), ("neutral", 0, 0)],
    "walk": [("squash", 0, 0), ("stretch", 1, 2), ("stretch", 2, 5), ("neutral", 3, 4), ("neutral", 4, 1), ("squash", 4, 0),
             ("neutral", 4, 0), ("neutral", 4, 0)],
    "windup": [("neutral", 0, 0), ("squash", 0, 0), ("squash", -1, 0), ("squash", 1, 0), ("squash", -1, 0), ("squash", 0, 0)],
    "lunge": [("stretch", 1, 1), ("leap", 5, 6), ("leap", 9, 4), ("leap", 12, 1), ("squash", 12, 0), ("neutral", 10, 0)],
    "hurt": [("hurt", -1, 0), ("hurt", -2, 0), ("neutral", -1, 0)],
    "death": [("hurt", -1, 0), ("squash", -1, 0), ("melt1", -1, 0), ("melt1", -1, 0), ("melt2", -1, 0), ("melt2", -1, 0),
              ("melt3", -1, 0), ("melt3", -1, 0)],
    "rest": [("squash", 0, 0), ("squash", 0, 0), ("hurt", 0, 0), ("squash", 0, 0)],
    "scratch": [("neutral", 0, 0), ("squash", 0, 0), ("neutral", 0, 0), ("stretch", 0, 0)],
    "stretch": [("stretch", 0, 0), ("stretch", 0, 1), ("stretch", 0, 0), ("neutral", 0, 0)],
}


def draw(anim, i):
    name, dx, lift = ANIM[anim][i]
    fr = Frame(96)
    fr.put(G[name], CX + dx, GROUND - lift)
    return fr.outline("o")
