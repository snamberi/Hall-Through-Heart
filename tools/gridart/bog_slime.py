"""Bog slime (hth-creature-boss-design): a swamp blob that swallowed something.

Fodder-to-standard enemy, about 24 px wide, facing right, light from the top-left.
One idea: a murky dome of bog water with a bone floating in it and a toothed
scowl. Slime rule (pixel-art-rules 54, 23): specular, base, reflected light on
the side away from the specular, shadow, a coloured outline; squash and stretch
keep the area near constant. Eight colours: outline, shadow, base, light,
specular, reflected, bone, bog muck.
"""
from gridart.kit import Frame, Part

PALETTE = {"o": "#1a2a2e", "d": "#2c4a40", "m": "#4a7650", "L": "#86ac5c", "s": "#e2eeac", "R": "#6aa294", "w": "#e2d6ae", "b": "#5a4a2a"}
GROUND = 72
CX = 47

G = {}
G['neutral'] = Part("""
........................
........LLLLLLm.........
.....LLLsLLLLLmmm.......
....LLLsssLLLbmmmmm.....
...LLLLssLLLLbbmmmmm....
..LLLLLLLLmmmmbmmmmmm...
..LLLLLmmmmmmmmmmmmmmm..
.LLLLmmmmmmooommmoooomm.
.LLmmmmmmmmmmoommmoommm.
.Lmmmmmmmmmmmmmmmmmmmmmd
mmmmmmmmmmmowowowowommdd
mmwmmmwmmmmmooooooommRdd
mmwwwwwmmmmmmmmmmmmmRRdd
dmwmmmwmmmmmmmmmmmmRRmdd
ddmmmmmmmmmmmmmmmmmmmddd
.dddmmmmmmmmmmmmmmmdddd.
..ddddddddddddddddddd...
""")
G['squash'] = Part("""
...........LLLLLLLmm..........
.......LLLLssLLLLbmmmmm.......
....LLLLsssLLLLLLbbmmmmmmm....
..LLLLLLLLLLmmmmmmbmmmmmmmmm..
.LLLLLLmmmmmmmmmmmooommmoooom.
LLLmmmmmmmmmmmmmmmmoommmmoomm.
LLmmmmmmmmmmmmmmmmmmmmmmmmmmmd
mmwmmmmwmmmmmmmmmmmowowowowmdd
mmwwwwwwmmmmmmmmmmmoooooooRRdd
dmwmmmmwmmmmmmmmmmmmmmmmmRRmdd
.ddddmmmmmmmmmmmmmmmmmmmmmdddd
...dddddddddddddddddddddddddd.
""")
G['stretch'] = Part("""
.................
......LLLLm......
....LLsLLLmm.....
...LLsssLbmmm....
...LLLsLLbbmmm...
..LLLLLLLmbmmm...
..LLLLmmmmmmmmm..
..LLLmmmmooommoo.
..LLmmmmmmoommom.
.LLmmmmmmmmmmmmm.
.Lmmmmmmmowowowmd
.mmmmmmmmmoooommd
.mmmmmmmmmmmmmmdd
.mwmmmwmmmmmmRRdd
.mwwwwwmmmmmmRmdd
.mwmmmwmmmmmmmmdd
.dmmmmmmmmmmmmmdd
.ddmmmmmmmmmmmddd
..dddmmmmmmmmddd.
...dddddddddddd..
""")
G['leap'] = Part("""
........LLLLLLLm.......
......LLLsLLLLbmmm.....
....LLLsssLLLLbbmmmm...
..LLLLLssLLLmmmbmmmmm..
.LLLLLLLLmmmmmmmooommoo
LLLLmmmmmmmmmmmmmoommmo
mmmmmmmmmmmmmmmmmmmmmmm
mmmwmmmwmmmmmmmmowowowo
dmmwwwwwmmmmmmmmoooooo.
ddmwmmmwmmmmmmmmmRRdd..
.dddmmmmmmmmmmmmmddd...
...ddddddddddddddd.....
""")
G['hurt'] = Part("""
...........LLLLLLLmm..........
.......LLLLssLLLLbmmmmm.......
....LLLLsssLLLLLLbbmmmmmmm....
..LLLLLLLLLLmmmmmmbmmmmmmmmm..
.LLLLLLmmmmmmmmmmmoommmmmoomm.
LLLmmmmmmmmmmmmmmmmmoommmoommm
LLmmmmmmmmmmmmmmmmmmmmmmmmmmmd
mmwmmmmwmmmmmmmmmmmmmoooommmdd
mmwwwwwwmmmmmmmmmmmmoooooommdd
dmwmmmmwmmmmmmmmmmmmmoooommRdd
.ddddmmmmmmmmmmmmmmmmmmmmRdddd
...dddddddddddddddddddddddddd.
""")
G['melt1'] = Part("""
...........................
.........LLLLLLLmm.........
....LLLLLssLLLLLbmmmmm.....
..LLLLLLsLLLLLmmmbmmmmmm...
.LLLmmmmmmmmmmmmmmmooommo..
LLmmmwmmmmwmmmmmmmmmoowowmd
mmmmmwwwwwwmmmmmmmmmoooomRd
dmmmmwmmmmwmmmmmmmmmmmmmmdd
.dddddmmmmmmmmmmmmmmmmddddd
.....dddddddddddddddddd....
""")
G['melt2'] = Part("""
...............................
.....LLLLLLLLLLLLmmmmmmbmm.....
..LLLLssLLLLLmmmmmmmmmmmmmmm...
.LLLmmmmwmmmmwmmmmmmmmooommmd..
mmmmmmmmwwwwwwmmmmmmmmmmmmmRRdd
.dddmmmmwmmmmwmmmmmmmmmmmmmdddd
.....ddddddddddddddddddddddd...
""")
G['melt3'] = Part("""
..................................
.....LLLLLLLLLLLmmmmmmmmmmmmm.....
..LLLLLLmmmmmmwmmmmwmmmmmmmmmmm...
dddmmmmmmmmmmmwwwwwwmmmmmmmmmmddd.
...dddddddddddddddddddddddddddd...
""")
for _p in G.values():
    _p.anchor = (_p.w // 2, _p.h - 1)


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
