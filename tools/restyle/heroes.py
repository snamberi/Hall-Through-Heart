"""Hero figures shared by the style candidates: typed rows, one character
per material, coloured by each style (32 px tall with the outline).

Characters: h/H/d hair (base, light, shade), s/S/k skin, o eye, w glint,
c/C/x tunic, t/T belt, y buckle, p/P trousers, f/F boots, M/m blade,
r/R scarf, b/B pack.
"""
from kit import Canvas

# About 3 heads (classic, retro).
THREE = """
.....hhhh.....
...hhHHHHh....
..hHHHhhhhh...
..hHhhhhhhhh..
.hhhhhhhdhhh..
.hhhhhhdSSdS..
.dhhhhdSSSSS..
.dhhhkdSoSSo..
.dhhhkSSoSSoS.
..dhhkkSSSSSs.
...dhkkSSSSS..
....d.kkkss...
......kkk.....
....xxcCCcc...
...xxxcCCccc..
..xxxccCcccCc.
..xxxcccccccC.
..kxxccccccCcM
..k.tTTyttt.sM
....ccccxcc.sm
....cccxxccc.m
....ccxxxccc..
.....pP..pP...
.....pP..pP...
.....pP..pP...
.....pp..pp...
.....pp..pp...
....fFf..fFf..
....fff..ffFf.
"""

# About 4 heads (rich): a scarf and a pack, a traveller.
FOUR = """
.....hhhh....
....hHHHhh...
...hHHhhhhh..
..hhHhhdSSh..
..hhhhdSSoS..
..dhhhkSSSSs.
...dhhkSSSs..
....dhkkSS...
....rrRRrr...
...rrRRRrrr..
..bbxcCCccc..
.bBbxcCCcccc.
.bBbxcCcccccM
.bbbxcccccCcM
.bbbxcccccCcm
..kxxtTTyttCs
..k.xcccccc.s
....xcccxcc..
....xccxxccc.
....xccx.ccc.
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pP..
.....pp..pp..
....fFf..fFf.
....fff..ffFf
"""


def draw(rows, colours, outline, w=24, h=34):
    cv = Canvas(w, h)
    n = len(rows.strip("\n").split("\n"))
    cv.rows(rows, 4, h - 1 - n, colours)
    if outline:
        cv.outline(outline)
    return cv.image(), h - 2
