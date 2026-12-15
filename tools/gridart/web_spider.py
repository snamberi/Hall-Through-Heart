"""Web spider: a dark green spider whose abdomen is a bone skull, with two
deep sockets, cracks and small spikes along its crown; pale bars run down
from the skull into the dark body, and eight long legs arch over it.

Copied 1:1 from the user's spider reference (December 2026), as asked: each
of its ten poses follows the reference frame pixel for pixel at the game's
pixel size (each 3x3 block of the reference image is one game pixel), in the
reference's own tones: dark greens for body and legs, grey-beige bone for
the skull. The standing poses are lined up on the abdomen so the walk does
not jitter.

Poses and rows: spider_kit.py.
"""
from gridart import spider_kit as K

# The reference's own tones: outline (a dark bone ink round the skull), body
# darks to lights, the bone.
# The digits are the darker edge inks the house restyle gives the outline
# (tools/monster_restyle.py), baked in so running it changes nothing.
PALETTE = {"o": "#101912", "p": "#34362a", "d": "#1b261f", "m": "#25312a", "n": "#2d3c2f", "l": "#374734", "h": "#4c5640", "k": "#525b48", "b": "#686a59", "B": "#807c6b", "W": "#958f7d", "X": "#aaa48f", "2": "#413d3a", "5": "#0d110f", "6": "#393632", "7": "#262824", "8": "#181c1a", "9": "#2f2e2b", "A": "#4a4641", "C": "#201c1f"}
PALETTE.update(K.SHADOW)

# Where each pose's body sits, for its shadow (x in the poses' grid).
CENTRES = {0: 30, 1: 30, 2: 30, 3: 30, 4: 29, 5: 28, 6: 30, 7: 30, 8: 32, 9: 31}

POSES = {
    0: (6, 22, """
................pp
...............pWWpppp.pp
............pppXWWWWBBpWWppp
...........pXXXWWWWWBWWWWWWWp..........pp
.........ppXXXWWWWWWWBWWWWWWWp..o.....pbbp8
........pWhdXWWWWWWWWWWWooWWWWp8oo....pbbhp
.......pWhhodXWWWWWWWWWooo2nWW2mmo...dlBhhhppp
......8dhhhooXBWWWWWWBWooonnnbkodoo..dlBhllbBBp
......pllll2WWBBBWWWBBWWomnnnBbkodooodmblbbbbbBp
.....pWllldWWBBBBBBBBBWWmoddBbddodooddmbbbbbbbo5
....pWWWWdWWWBBBBBBBBBWWWddBbdmmdoddmmmbbbhbommo
....pWBWWWWWBBBBBBBBd6BWWWWWdndddlbbBllbbhhomdmo
...pWWWBbBBBlddWWBoodlmWWWWWnnddmlbBBllllmmmdmmo
...pBBBbmlBlddoWWdddllmmBBB2nndmnlbBhhlldmmnnmddo
...pbbbdlmddmmWWWodlllnnBBk7nnmdnlhBkhlmdnnmnhmdd8
...pkkbdlmnnnWWWWoollndnnBkdnmmonnhBkllmmnnmnhmodn8
...8okbdnnnnn2WBBmmlnddnnBBdnnoodnlBBBlmmmmmmmmmodn8
....8pp8nnnnnomBbmllnddnnmldmnmddnnlBBlmmddmmdmdmdn8
....o...8mmmmmmbbllln8nnnnmldmndddnBhhlddddmmmdmmmdm8
........ommmddddlllnn88nnnnmomnmdoBBhllbdoodmmnldddmn8
.....ooommnnddddllln8..8nnnmoommddBBbkbbp..ommnlddhdmn8
.....ooooo8nmmlmllld....8nn8oommmdolkbbp....ommlddhhd8
....oooo...8ommlllnn8...o88...ooooodlbddo...omnnhddp8do
....oo.......oollmo8oo............o.dp8mo....8nnhoo..ooo
..ooo.........dlmoo....................omo....8nn8o..ooo
.ommo.........8noo.....................ooo....8n8.....oo
.ooo..........8noo......................oo....o8......oo
.oo...........omo.......................oo....ooo.....oo
ooo..........ommo.......................o......oo.....oo
oo...........ooo...............................oo.....oo
oo...........oo................................oo......o
o............oo................................oo......o
.............oo.................................o
.............oo
.............o
"""),
    1: (4, 23, """
..................pppC.pp8
...............pppWWW2pWWp..p
.............ppWWWWWWBBWWWppWp
...........8pWXXWWWWWWWBWXXWWWp8ooo
..........pdhWWXWWWWWWXWWXomWWWoomdo...o8
.........phhhBBWWWWWWWXWXommoWWommmdo..8nd8...pp
........dlhlmoBWBWWWWWWWXommdoBkoodmmoodnl6p8pBBp8
.......oollmmoWBWWWWWWBBXoonndBBklodooodnlBB6llBoo
.......8olmmoBWBBBBBBBBBWWoddBBkmdlddmdmlBBbkldddd8
.......pWmmoBWBBBBBBBBBBWWWdWWmmmmdddmdmmBbkddodddn8
......pWWWWBWWbbbBBBBBmBWWWWWWmnmdmnlllmmbkkddddddnn8
.....pWWBWWBWWoooBBBommmBWWWW2nmdmnlllllmmm7omnmkkhnn8
.....pWBBBkkddoooWBmmmlllBBBbmnddnlllklnnddnmnnmmlhnnoo
.....pbBBdnddddoBWmmmmllllBb9nmn8nnlllkhndnmmmnmmllhddo
.....pkbdnnnnnndWBmoollnnnBb9ndddmnllllhdmmmmmnnmllldoo
.....pkbmnnnmmmmWbmollnnnnmmonndodmnBWlmmmmdmmdmmddmlndo
.....phhmmmmmmoobBooddnoonnmddnnddmmkBWmmmddmmdoooomnnndo
......pnnnmmmmmdbBp...8oonndddmmdddmkBBBBooodmmo...8nnnn8
.....omnnmdddddddp...oooonlmmomnndmdmBBBBooodmmo....8nnn8
....omnnmommmdddo....o..8nllnnddmddmmbbBp8oodmmo.....8nn8
....8mmmoooommmoo........8nnn8oodmodmopp...omdmmo....omn8
...8nnmo....oooo.........o888...oooooo.....ommdmo.....omo
...8nmo........o.........o..................omddmo.....oo
..8nmo......................................omdomo.....oo
.ommo.......................................omoddo.....oo
.omo........................................oo.odo......o
.oo.........................................o...oo......o
ooo.........................................o...oo......o
oo..............................................oo......o
oo...............................................oo
o................................................oo
.................................................oo
.................................................oo
"""),
    2: (5, 22, """
.................pp.p
...............ppWWpWppp.pp
.............ppWWBBWXBBXpWWp
...........CpWWWBWWWXWXXXWWWpp
..........p2WWWBWWWWWWWXXWWWWWp
.........pbhmWWWWWWWWWWXXooWBWooooo....oo
........pbhhmdWBWWWWWWWXdoo2BBodmodo...o8....pp
.......plllldWWBWWWWWWWWdomllBBdmdoo..odn8pppBBp8
......pWllll2WWBWWWWWWBWWmmlddWWddnoooodnnbkbbBBp
.....pWBmmmlWWBBBBBBBBBWWmoddbhhddndddddnBbbkhhp8
.....pWWBB2WWWBBBBBBBBBWWWddbWmddodddddnBBkbb9p
.....pWWBBWWWBlBBBBbbddWWWWWWmnnddBBBknnbbkmdd8
....pBBBBBBWBlddBWoo9nnWWWBWWnnddkBBBkhhlbmdmm8
....pBBBll6oodddBWoonlllnBBBmlldlhkBBhhldommmmn8o
....pBBBllnodndbBBoomllnnBWmmlldlhkBBhhldmmmdnnoo
....pBBnnnnnnnnbBBommmdnnWWomlldllhWWhlldmmmmdmmmoo
....8oBnnnnnnddbBmmlmdddnmWomnllllhbWhddmmdmmmmnnddo8o
.....8nnnnnnndombmmlndddnmmmmnnnmnlbbBddmmddmmmnddomn8
.....8nllmm88mmmmnnndddonnmmmmnmnmmbbBWdmmmdmmmdmmommn8
.....8nlddo..oddnnnddllmnlnnmmnnmdodBBWbddoommmommoommo
....8nnmddo...odnnmolllnmllnnmnmmmdddBbbbp..ommmdo..ommo
....8nmoooo...o8nmdollllmnlo8o8moddddbbbp....ommdo...omo
...8nmo.........8mdllllln8do...ooodddmmm8....ommn8...omo
..8nmo..........oooddddd8.........ooomdmo.....omn8....oo
..ommo...............................oddo......8nmo...oo
.ommo.................................odo......ommo...oo
.omo..................................odo......omo.....o
.oo....................................oo......omo.....o
ooo.....................................o.......oo.....o
oo..............................................oo.....o
oo..............................................oo
o...............................................oo
................................................oo
.................................................o
"""),
    3: (2, 23, """
...................ppC.pppp
.................ppWB2pWWWWp.pp
...............ppXXWBWWWWWWWpWWp
.............ppXXXXWWWWWBWXXXWWWp..........o
............pBddWXWWWWWWBWXXWWBWWp8oo....odop
...........pBhhdoWWWWWWWWWXXoodBWddddo..oolhhp..pp
..........8dhhhdoWWWWWWWWWXoomddWddddo..8nlhhbppBBp
..........phhll2WWWWWWWWWBWoomdddBbdddo8nnnnBbbbbbp
.........C2lll2WWBBWWWWWBBWWomddBBbododmnnnBbbbnnlld
.........pWll6lWWBBBBBBBBBWWWddBBdddddmmmnbBbblndlln8
........pBWWBBWWBbbBBBBnnWWWWWWWddoddBBbnmbbllddnllbn8o
........pWBBWWWBoooWWBdddmWWWWW2ldolBBWbblmllddnnmlbbn8
........pBbbmWWdoooWWdddllmBBBBmldnllBWbhllddmmmndmlbmn8o
........pbbmmddoddWWBodlllnnWBmnndnlhBWhlldommddmndbbbmmo
........8obmmmmoddWBBomllnnnWBmnnomllhBWlmdmmmmdmmmdlbmmoo
.........8nnnnndddBBmmllndnnnBmnnnomnlBBllmmmmmmdmmddlkkoo
..........8nnnnndoBblmlnddnnnnnnnnddmnlbbmmmmmmmoodddnnkooo
.........ommmmmmmmlbllld8nnnnnnnnnndmnbbbmmmmdmmmodddnnnloo
........ooomnmmmdddlllld.8omnnnomnnodnbbBmmdddmmnnooo8nnnld
....88ooooo8nmmddddllld...omnnnddmnmdlhbBoodolddnn8...8nnd
...8nnmo....8ommmddllld....omn8oodnmdolhp8.oonldn8....oo8
..8nnmo.......oooollloo....oo8...o8ooodp....8nmddn8....oo
.ommmo...........ooldoooo.oo................ommoommo....oo
.ommo.............od........................omo.ommo....ooo
.omo.........................................o...omo.....oo
omo..............................................omo.....oo
omo..............................................omo......o
oo................................................oo......o
oo................................................oo......o
o.................................................oo......o
o..................................................o......o
...................................................o
...................................................o
"""),
    4: (4, 16, """
.............................................ooo
.........................................o8.oddoo
.........................................8n8modn8
.............................oo.........8nnmdmmdn8o
.............................oop8.......8nmddddd8ooo
..................p..........ookp......ommdmdddo...oo8
.............88..pWppp8....oodbkkp.....8mddnmmdo...oon8
.............p6ppWWWWWoCpppoddkbbdo...8nmmddnddo....o8n8
...........ppWBBWWWXXWW2WWBodddbbdddo8nnnnnlllddo.....8n8
..........pXXWWWWBWWXdodnBBodddlllhlomnnnnnnlddoo.....8n8
.........pXXXWWWWWBWWodmnnBddddlBBhlmmnmnnmndldoo......8n8
.......8pWWWWWWWWWWWWdomnodddddlBBhhmmmmmmmmmdddo......8n8
.......pWWWWBWWWWWWBWBoondddlddlkkhlddnmmmmdmmddo.......8o
......pbbbbWBWWWWWWBBBB2Wdddlddlllllddmnnmmmdooddo......oo
......pbbbbWBWWWWBBBBBWWWWdnlddmllnnddmmdndmo..odo.......o
.....pBBbbXXBBBBBBBBBBWWWWdnnnodmllmndddddmo....oo
.....pbbbbhXWBBBBBBdnnhhBBddnnnddllmmmdoodmmo...oo
....pWbbbhWXWBBBBBdnnmmmnBB6nnnndddmmdoodmdmo...oo
....pWbbnnWWBBBBWdonmmllnBBBmnnnddddmdddddddmo..oo
....pWWkkWWWWooWWddmmllnldBBmnnnndmmdoddoooomoo
...pBWBBWWWoodoWBBmmmhhndnnpmmmmndmdo.ooo...omo
...pBWBBBddoodoWBBoollndon8.omoommoo...oo...omo
...pBBBmodnndmoBBBdddddoo8ooooo.oo.....oo....oo
....pBBmmmmmmmmmWbdo..o....ooo.........oo....oo
.....pBlnnmmndddWboo..o.....o..........oo....oo
.....dlllnmmndddbboo..........................o
.....8nllmddnn8ooddd..........................oo
.....8nnndodd8..oddldoo.......................oo
....8nmn8o.oo....omllooo.......................o
...8nnm8........ommlloo
...8n8o.......oooommdo
..oo8.........oo..omdo
..oo..........o...omdo
.ooo..........oo..omo
.oo...........o...omo
.o................oo
oo................oo
o.................oo
..................oo
..................oo
..................o
"""),
    5: (5, 14, """
..................................p
.................................pBp8
.................................pbBp
.................................pbBBp...pp
..................................pbmm88pbbp
..................................89bbnnllld
................8C..p.............phkbnnmlmmo
...........8....p2ppWp...........phhkbmmmkkp
...........pppppWWXWWWppp8.oo...dlbhhmmmhkn8
..........pXXWWXWWXXXWWWXooo8...dlmbhmmohhnn8oo
........ppXXWWWXWWXXddnBXdddn88dlmmmnnmmddmmoooo
.......pXXXWWWWWWWWdonnmBBddndnlllllmmmmmdmoo.oooo
......pWXXXWWWWWWWWddnnmmBddddnlbhhlnmnnnnoo...oodo
.....pWWWXWWWWWWWBWWodnmmBdodnlBbllldnnnnnn8....oddoooo
....pWWWWWBWWWWWWBBWW2nmBBddnnlBBllddmnnnnn8.....ododdmo
....pWhh2lWBWWWWWWBWWnmWWdddnnnlBkdddmnnnnmmo.....oodommo
...8dllldlBBBBBBBBBWWWWWWdddommnlBkdmmmnnmoo......ooo.ooo
...plllldWWBBBBBBBnnWWWWWdmnmomnlkbbmmo88oooo......o....o
..pWllldlWBBBbBBBdoommWBBdmlnmomnhbbmmo....o............o
..pWlldoWWBbbbWWodmmlldBBBmlnnmoddhmmmo
..pWWllWWWBl9AXWommmllndBBdnnnnddmmnnmo
..pBBBWWWWlddXXWmmdlllndBBBdnmnnmmmmnn8
.pWBBBbbbooddXXWmddlln8nnlBdnmmmdddmdmmoo
.pBWBBnnooommoWWddoddoonlllndommddooodmmo
.pBBBBhmmmmmddBBBp...oo8nnnn8ooooo...ommmo
..pBb6hmnnnndddBbp..oo..8nn8..........ommmo
..pbbbmnnndddddbp..oo....88............oomo
...pbmllnoddmmon8..oo....o...............omo
...8onnndokmdnn8...o.....................omo
....ommd8pkdmm8...oo......................omo
...ommdo..poooo...o........................omo
..ommmo...8ooo..............................oo
..omdo....oo.................................o
.oddo.....oo.................................oo
.ooo......oo..................................o
.oo.......oo..................................o
.oo.......oooo
oo.........ooo
o..........oo
o..........oo
...........o
...........o
"""),
    6: (5, 23, """
.................pppp8o.8..............o
..............pppBWWWoop6pp...........oo
............ppXXXBWWWBBWBBBp.........oomo
..........CpXXXXWWWWWWWWWWWWp8oo.....ommmoo..pp
.........pAXXXXBBWWWWWWWBbbWWoooo...odmmmdm8pBBp
........pBkmmWWBWWWWWWWBoomWWWnndo..odmmbbdmBBbbp
.......pBkhmdWBWWWWWWBWWoomnllldddoodmmmbbkkkkbbp
......ookhhhdWBWWWWWWBWnommnllkkoooodmmbbnnkhhmo8
......8ohhhmWWBBBBBBBBWWnmmnhllkooondmmbllkllhnmo
......plllmoWBBBBBBBBBWWWmmhhmmmdonnkmmllhlnnlnnmo
.....pWBBB2WWBBBBBBBBnWWWWWWWnndmnBBkkkmhhloomlndo8o
....pWBBBBWWWbbbbbBdnnnWWWWW2ndddBBBBkhnmddmmmmmddnmoo
...pBWWBBWWWboobBbodnnmmWBBmmnddllBhhhnnddmnnlnmdkknmo
...pBBWBbbWooooBBdddnmmmBBB6nlmmllkklllddmmmmlnmmdhko8
...pBbBBb92odooBBooomlnnnBB6nlldnlblllddmmmmonmdmmmhkp
...pkbb6mmnndn6BBoomllndnnBommmndnlbBmmmmmmnmmoodmdmkp
....pkbbnnnnnooBBoollndonnBommmmomnbBBdmmmmnmoo.oddm78
....8onllmmmmomBBBlllmomnnnnommdmdmBBBBdmddmmo...omnn8
.....8nnnmmmmmdBBllllmoomnnnodmmdddlBBooooommo....omn8
.....8nnmmnmnmdddlllld..8nnnmdmmmddlBp8oo.odmo....ommo
....8nmdo8nnnnmdmllld...oonmooommddop......odmo....omo
...8nmdo..88nnnmhhloo....o8o...ooooo8......odmo.....oo
...ommo.....88omhhn8o......................odmmo.....o
..ommo........o8nn8........................oodmo.....o
.ommo...........88.........................ooodo
.omo............o..........................ooodo
omo.............o..........................ooooo
omo...........8oo..........................o..oo
oo...........8n8...............................oo
o............8n8...............................oo
o............ooo................................o
.............oo.................................o
.............oo
.............o
"""),
    7: (5, 23, """
................ppp....p
..............ppWBBppppWp
.............pXXWWWWBBWWWppp..........oo..o
...........CpXXWWWXXXBBWWWWWpp.oo....ooo..o
.........8pAXXXWXXXXXWWXW2WWWWpodo...ommooo
........oohddXWWXXXXXWXXooomW2mmdoo..ommmoo
.......oohdddXBWXXXXXWXXoommnWoddddp8dmmmoo
.......dlllddWWBWXXWBBWWommnBBBmmddkdmdmo....oo
......plllldBWBBBBWWWBWWWomdBBdodddkdmmo....odoo
.....pWllldlWBBBBBBWWBWWWmddBdoooddnnmmo...oddooo
.....pWWW22WWBBBBBBBBnWWWWWWdmmdlkWhlnn8...8nn8
....pWWWWWWBBBdBBBBddnnWWWWWdndlkWWhhllmo88nnmo
....pWWBbbbbddddWdddnnmWWBBdnndllWWWlllmmnnnmmmo
....pBBblloodddWBddnnlmnWBBdnndllWWlllmmnnnmllmo
....pbbbllmmoddWB6nnllnnnBdnnmmnllkklmmmnnmmnndo
....pbbbnlnnoodWBllmmddnnBoonmomnlkkkmmmmmmmdmmdoo
....pbbnnnnnndddlllnddddnnhomnmonnkBBmmmmdmmmddddo
....8ollnn8nnoollllndnddnnhdmmmodnBBBBlddmmmmddddo
.....dllnmmmmmonnnndnnn8nnnddmmddnlBBBlkooddmmmddo
....8nnmmmnddddnnndlllno8nnndnnnddlbBBkmo.odmmmldo
...ommmoo8nndoo8nddnlnnnnnn8o8mmodolbmmo...ommmldo
...ommoo..88o...8onnnnnnn88...oooooommo.....ommmddo
..ommo..........oo8888888.........oooo......ommmddo
..omdo..............................ooo......omndo
.omdo...............................ooo.......8noo
.omo.................................oo.......8n8
.oo..................................oo.......8n8
ooo..................................o........8n8
oo.............................................8o
o..............................................oo
o..............................................oo
................................................o
"""),
    8: (11, 31, """
............ppp......p
..........ppXWWppppppWp
........ppXXXWWXXWWWWXXpp
......ppXXXXWXXXXXWWXXXXWp
.....pWBBWXWXXXXXXWWWmmWWWp
....pWBWWBWWXXXXXXWWWmmmWW2C.o......oo
...pWWWWWBWWXXXXXWWWoomnmBWo8mo.....ooo
..pWWWWWWWWWWWXXWWWWoomndBWWnmo.....ooooo
..pWBWWWWWWWWWWWWWWWWomddWWWmndo.....ooooo
.pWBBWWBBBWWWWWWWBWWWWddWWWddmdd8o......oo
.pWWWBBWWWWWBBWWBBWWWWXXWmddmmmdn8......oo
pWWBBWWWWWWWbBBoooWWWWWWWdmddnhkWn8o....odooo
pWWBBbBBBddobWooddmmBBbbnnndnhkkWWndo.ooddmmdo
pWBBbBmmddddWWooommmBbbbnnmnlhhBWWWdodommmddmo
pBBbllllmmnnWWoommmddbb9nndmlhBBhhhddllnnmmdmo
8obb9llnnnnnBBommmnddbboonndnllBhhhlllllnmmmdmo
o8pp8nnnnnnnBBmodnnndnnoomnmmnlBBhmnnnnnnnmmdmo
....o88888mmBbddnnddonnndmmmmmnWWWmmmmnnnmmnmdo
..........ombndnndonommmmddmmomWWWmommddndmmnoo
..........odddnddoonndddndomnmmmWWoomddddmddmooo
..........oddd8onnnnmonnnnomnnmmhWoooooooodooooo
..........odmmnnnnnnmmnnddoommmmohp.....oodooooo
.......ooodmddmmdddodddooooooooo5p........oo..oo
..........oooooooooooooo..................oo
"""),
    9: (9, 31, """
..............ppppppp
............ppWWWXXXXpp
.........pppXWWWXWWXXXXpp
.......ppWXXWWWWWWWWXWXXWp
......pBWWXXWWWWWWWWWXmmXWp8
.....pWBWWWWWWWWWWWWWWomnWWoo.8
....pWWBWWWWWWWWWWWWWoomnnWdd8n8
...pWWWWWWWWWWWWWWWWWomnnnWWWnn8
...pWWWWWWWWWWWWWWWWWhmdnnBWmmn8..oo
..pWWWWWWWWBWWWWWWWBWWhddBBBnndmoom8
..pWWWWWWWWBBWBBBBBBWWWWWBBnnddmmmhn8o..8
.pWWWWWWWWBBBBBBBBomWWWWWBBmmdhhhhhndoo8n8oo888
.pWBWBWWWBh6BBBBoommWWWBBomldhhhhkllnddndddmnnn8
.pWWBbbbbhoooWW2ommdddbboolmohhhkkllldodmmmnmmmmo
.pbbbbbddooooWWWodnddobb9llnnlhhkbnmlddnnmmnoodmo
.pbbbookooddBBWWddndooobomlnnlhhkbnmddknnnmnndodmo
8pbbdookkommBBWddddmmoo9omnnnnllBBnddkhlnnnnddkddmo
..pddookhmmdbbBddommmooloonnoonlBBBdllhlnnnnndhkdmo
..8mmdoohddddbbommmomndlooonooonBBoollnnnmmmmdhhmdo
...omdoddddoooommooonmoooooodoodmmoommmnmmmddoohp8do
....oododddoodooddmmdddmmmmodmodmoooooo8odddddop..oo
.....ooooooodddmmmmmmmmmmmmodmddmooo....ooodmdo...oo
........oooodddddoddodddooooooooooo........oomdo...o
...........oooooooooooooo....................oo
"""),
}
_PARTS = K.parts(POSES)


def draw(anim, i):
    return K.draw(_PARTS, CENTRES, anim, i)
