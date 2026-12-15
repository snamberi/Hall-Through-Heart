"""Giant spider: a dark slate spider with two green bands curving down its
big round abdomen, a small head tucked under its front legs, and eight
long legs arched high over the body (four reaching forward, four back).

Copied 1:1 from the user's spider reference (December 2026), as asked: each
of its ten poses follows the reference frame pixel for pixel at the game's
pixel size (each 3x3 block of the reference image is one game pixel), in the
reference's own dark tones and outline. The abdomen's shading and the two
green bands were redrawn clean so they hold still from frame to frame, and
the standing poses are lined up on the abdomen so the walk does not jitter.

Poses and rows: spider_kit.py.
"""
from gridart import spider_kit as K

# The reference's own tones: outline, body darks to lights, the green bands.
# The digits are the darker edge inks the house restyle gives the outline
# (tools/monster_restyle.py), baked in so running it changes nothing.
PALETTE = {"o": "#0e1815", "d": "#182021", "m": "#212a2b", "n": "#293435", "l": "#303d3e", "h": "#445248", "q": "#284127", "g": "#36572d", "G": "#4d7c31", "Y": "#66a03c", "2": "#24361b", "3": "#2e4420", "5": "#16191d", "7": "#1b271a", "8": "#181f14"}
PALETTE.update(K.SHADOW)

# Where each pose's body sits, for its shadow (x in the poses' grid).
CENTRES = {0: 30, 1: 30, 2: 30, 3: 30, 4: 29, 5: 27, 6: 30, 7: 30, 8: 32, 9: 31}

POSES = {
    0: (7, 23, """
................ddd
...............dlll2oddd...............o
............38dllllG2llldd...........oomo
........dd23YqllllGYqllllld5..o......ommmo
.......dllGYqlllllGYqlnnllln5odo....ommmnmo
.......dlGYqlllllGYqllnnnlllnodo....ommmmnd5555
......dllGYqlllllGYqllnnnlnnnnddo...oddmmmdnnnn5
.....dllGYqlllllGYqllnnnnlnnmnddo...odddmdnnnnn5
....dlllGYqlllllGYqllnnnlmnddmmooomodddhmnndddnmo
...dllllGYqlllllGYqlnnnnlmddddmooohdddhddmddddddmo
...dllllGYqlllllGYqnnnnllmdllddooohdddhdddoddommn5
...dllllGYqllllGYqnnnnnllldllddooolmmnddddhhommmmn5
...dllllGYqlllmGYqnnnnmmlddllldonllllnmllmhomnmnmm5
...dllllGYqllmlGGqnnnllmdddmlldnnllnnmlllllmnmddnmn5
...dllllmmllllnngGqnllmdddddmnnnnnnnnllnnlnnndmdnnn5
...oommmmlllnnnngGqllmddddllddmmnnnnnlnnnnlddodmdmn5
...omn5nnnnn5nnnnmlllddddollnoomdnnn5nnnmmnndddmmmnn5
...oddnnnddndonmmmlldddmodnnnldmmdd5dmmmmmmnmnmmnmmnn5
....odlnnoondommmlllddoomddndlddmmdnodmmmomnnmmdmn5nn5
....dlnmommmmoodlllndooddddddddommdnnoddo.5nnmddmmdmnn5
...5nlmoddddddddllnooddddddooodoodddlodo...5nnmdddmomn5
...dln5.ooommdolllmdddddddo..ooooodolodo...5nnnhddoo5n5
..5nn5.....ooodllmmmmmdooo.....oo.oodooo....5nlhhm...5o
.oon5........omnmdooooo...............ooo....5nlhoo.ooo
.5n5.........5nmdo....................ooo....5ndmo...oo
5n5..........dlmo......................oo....o5.......o
5n5..........dld.......................oo....oo.......o
o5...........ooo.......................oo.....o.......o
oo...........omo........................o.....oo......o
o...........omo................................o
............omo................................o
............oo.................................o
............oo
............oo
"""),
    1: (4, 25, """
.......................2odd..............oo
..............o5dd....2G2llddd...o......ommo
.............38qlldd23GGlllllldoooo....ommmm5o55
............3YqlllllGYqlnlllllnmodo....ommmmn5nn5
...........2GYqllllGYqllnnnlllnmddo....ommmd5nnn5
..........2GGYqllllGYqllnnnlnnnndddo..odddhhnnnnn5
.........dlGYqllllGYqllnnnnmnnmndddd5ooddhhnnnddmmo
........dllGYqllllGYqllnnnnmmmmmndddnmdddhhnmdoodddo
......5dllGYqllllGYqllnnnnnmmollndonnnmdhhnnmdhooddmo
.....5qlllGYqllllGYqln5nnnmmmlllodllhllnmmnmmhmmnnnmo
.....5qlllGYqllllGYqn5nnnnmmollodnllhlllnmmddnnn5nlmdo
.....5qlllGYqmmllGYqddnnnmmmllldnnllllllndonnnnnodmldo
.....5qlllmlllllGYqn5nnnmmmdllldnnnnlllnndnlldddhomnnmo
.....oollmllllmlGYqnnnnlmmmdnlnnmnnnlnlmmllnnddohhdmnlmo
.....odmmllllmddGGqnnnlmmmnddnlndmnnnnmdllnmnnmhhhhdmlld
......odnnnddnod2nnnnlmmmdnndmnnodmmmmdmdmmdmnmhhhhmdnn5
......5nnnddnnn5nnnlllmmdddnmdmmmddmdmddmddomnnmhhqnmmnn5
......5nnnddnnn5nmllmmdddddomdommddmdddodooo5nnmhgqnnmmn5
.....5nnm5onmmmmmmllmdddddddddoommmnndddo....5mnngqn5omn5
....5nnmo.o5mmmmollldddddodddo.oomoddoooo....omnngq5..5n5
...dnn5o....oooddhhlddooddooo...ooooo..oo.....5nng7...ooo
..dlld.........omlldoooooo..............oo....5nn7.....oo
..5nd..........dlmmo....................oo.....5n5.....oo
..5n5..........dlmo.....................oo.....5n5......o
.5n5...........dlmoo....................oo.....o5.......o
.o5............dldo......................o......oo......o
.oo...........ood.o......................o......oo......o
oo............oo.................................o
oo............oo.................................o
o.............oo.................................o
..............oo.................................o
..............o
"""),
    2: (5, 23, """
................5dddd55
..............38qllllqq5dd
..........dd23YqlllllGYqlldd
.........dllGYqlllllGYqlnnlld...........oo
........dlllGYqllllGYqllnnnlld..o......ommoooo
.......dlllGYqlllllGYqllnnnllldooo.....ommmmmmd
.......dlllGYqllllGYqllnnnnlllnmmo....ommmmmllld
.......dllGYqlllllGYqllnnnnlllndmo....ommmmnnnnn5
.......dllGYqllllGYqllnnnnnllnnoddo..ommmmnnnommmo
......dlllGYqllllGYqlnnnnnlmlddnoooddommmmmndoddmmo
.....dllllGYqllllGYqlnnnnnlmddldddolldmnnmnddhdmmmo
....dlllllGYqllllGYqnnnnnlmddlllodlllmdmnnodhhodmdmo
....5qlllGYqlllllGGqnnnnmmmdollodlllllmdmoomhmnnnmdo
....5qlllGYqdmlllgGqnnnmmmddllldnllllllndomlmnnnmnmdo
....5qlllm38nmnnngGqnnmmmddollldnlllllnnomllnmnmdnnn5
....5qnnmmnnnnnnngGqllmmndoolllomnlllnndlnmnnddnndmnn5
....ommdnnnnnnnnnnlllmdddnodnnldmnnnmmdlnmmmndommmdnn5
.....odmnnnnnooomomlmddoonlddnnnddmmddonmmmmnnmmndmmnn5
.....omnnmommmooomlnddmmomlmddnndddodoodmmmmnnnnnmhdmn5
.....5nnmdddmmoodllnommmddmmddmndodmdoodoooomnnmnmhmdnn5
....5nnmodddddddlllmmdddddddooomnommnnmo....ommnn5m.5nn5
...5nnmooooommddllmdddddddoooooomoomnnmo.....omn5....5n5
..5nnmo.....ooollmodddddooo....ooooomnmo......o5......5o
..5nmo........oomooooooo...........oo5ddo.....ooo.....oo
.5nn5..........oo.....................ooo......oo.....oo
.5n5...........o.......................odo.....oo......o
.o5....................................odo.....oo......o
.oo.....................................oo.....oo......o
oo......................................o......ooo.....o
oo..............................................oo.....o
o...............................................o
o...............................................o
................................................o
"""),
    3: (1, 24, """
....................dddd
.................o5dllll222dd
................38qlllllGGGlldd....o......o55
...............3YqlllllGYqlnllldd.oo.....omnn5
..............3YqlllllGYqllnnnllldddo....ommmn5555
.............2GYqlllllGYqllnnnllldddo...ommmmmmnnn5
............2GYqlllllGYqlllnnnllnnodoo.odmmddmnnnnn5
...........2GGYqlllllGYqlllnnnmmdmdoddoodmdGGmnn5n5n5
..........dlGYqlllllGYqlllnnnnmdmddoddooddhGmnmdo5nnn5
........7dllGYqlllllGYqllnnnnmmddndoddlloohhmmmdhnmnnn5
.......7gqllGYqlllllGYqllnnnnmmdln5nnllllllmmmdlhhhmmnn5
.......7gqllGYqmlllGYqlnnnnnlldlldnllhhlllmmmdnlmhhhnmn5
.......5qnld2lmllllGYqnnnnnmmddlldnllhlllnmmmnodmmhhhhmn5
.......5qnmmllmddllGYqnnnnlmmddlldnllllllnmllldmmmmhhhhmn5
.......odmllllldlllGGqnnnmlldddlllnnllllmmnlnnnddmmhhhhmnn5
.......dlllllllodnnGGqnnmmmndddnnnmnnnmmdmnmmnnodomdhhhhmn5
......dlllmdddndoddnnnlmmddnndoonnmdmmdmdnmmmmmmmmdmmhggqmo
.....dllnmddddnnddddmlmmdddllooomnmmdmmddmmmomnnmhdddqqmqmo
....dlln5ooddn5ndmmmllddddddommoomnmnnnnoooo.omnnhhddmnnmn5
...dlln5...oddmmooolllddddoooddooonmmnnnoo....omnnhdmhnnnn5
...5nn5.....oooodddllldddoodddo..oooommoo......5nlhhmmhmmn5
..5nn5..........odhhlddddddooo....oooooo.......5nllhmmm5nn5
.5nn5............dlldoooooo.....................dlnhoo..5n5
.5n5............5nnn5...........................5nnn5o..ooo
5n5.............5nn5.............................5n5.....oo
5n5.............5n5..............................o5.......o
o5..............5n5..............................ooo......o
oo..............ooo...............................oo......o
o...............oo................................oo......o
o...............oo................................oo
o...............o..................................o
................o..................................o
................o
"""),
    4: (5, 13, """
...........................................oo
...........................................doddd
..........................................dllllld
.........................................5nllllln5
.........................................5nnlldlnn5
........................................5nnnod.dnn5
.......................................5nnndo...55n5o
.........................ooo...........5nndoo.....5n5
........................odddo....5....5nnnoodo.....5n5
..............dd238ddddommmmmo225n5o.oomnoooodo.....5n5
............ddllGYqllllmmmoddoGGnnno5omnddmodoo.....5noo
...........dlllGYqlllllllddoooGGnoonnnllmmmhhdmo.....5n5
.........38qlllGYqlllllnndoooohhmdd5nnllnlmhhhdmo.....5o
........3YqllllGYqlllllnnddooomlnlnnnnnnnlhnhhdmo.....ooo
.......2GYqlllGYqllllllnnoddomllnlnn5nnnnlnnmhddo......oo
......2GYqllllGYqllllllnndmddnllllnmdllnnnnnmhddo.......o
.....dlGYqllllGYqlllllnnndmmmnnllnnmdnnnnnnmmmooo.......o
....dllGYqllllGYqllllnnn5dmmdnnnnmmdonnnnmmmo..oo.......o
....dllGYqllllGYqllllnnnnomnmdmnnmddodnndmmn5..oo
...dlllGYqllllGYqlllnnnnnom5nmmmnnddddmmodmn5..ooo
...dlllGYqllllGYqlnnnnnnmodnnnmddddddmmo.odn5..ooo
...7lllGYqlllllGYqnn5nnlmmdnnnndodddmdo...oo5..oo
..7glllGYqlllllgGqnn5nllmdddnnnnommmoo.....5n5.o
..7gnnlGYqllllngGqn5nllmnndodmnnddmoo......5n5
..7gqnllGYqnnnnngGqdlllddnnmmddndooo........55
..ooqnnnnGqnnnnngGqllllddmnmmoo5ooo.........5n5
...5qmmnnn55nnnnmgGqlldoodmmmo..o...........5n5
...5nmmdnnnnnnmmmggqllodddddo...............5n5
...5nmddllnmmmmmdddllmoddddo.................5o
....5mdllnmmmmdddmmllmdddoo..................oo
....oollnmdmmmmdddmllmddo....................oo
....5nllddmddmmdoomllmdo......................o
....5nndooodddmmmmllldo.......................o
...5nn5o...oomddmlllmo
..oon5.......ooohnnmmo
..5n5.........oohnnmo
..o5..........oommndo
.oo...........ooommdo
.o............o..omo
oo...............omo
o................omo
o................ooo
..................o
..................o
"""),
    5: (5, 14, """
..................................od
..................................dld
.................................5nlld...dd
.................................omnnmo.dlld
.................................omnmdmdlllld5
.................................omn2GGnlnnmnn5
...............55oo5.............ommGGGnnmdmmmo
............dddnnooqdddd........omnmGGmnmhdddmmo
..........38llllGYqllllldooo....omnmhhmdohhlmld
.........3YqllllGYqllllllmddo...odmmhdmohhhnlld
........3YqllllGYqllllnllmdddo..odmhhmddhhnlldoo
......83YqlllllGYqllllnnnmmddoo5oomhdddlnnlld..ooo
.....doGYqlllllGYqllllnnnmmddoonnnlnddllnnnd....oooo
....dllGYqllllGYqllllnnnnmdmdoolllln5nlnnnn5.....o.oo
...dllGYqlllllGYqllllnnnnmdlldllllln5nqqnnmmo
...dllGYqlllllGYqlllnnnnnmnlldnlllnnnnllnnnmo
..dlllGYqlllllGYqlllnnnnmonndonnllnddnnnnnnn5
..dlllGYqlllllGYqllnnnnlldnnnodnnnndommnn55oo
..dlllGYqlllllGYqlnnnnnlmddnnnddnnmdodd55..o
.5qlllGYqlllllGGqnnnnhhmddomnnmddnmdooo
.5qllllGYqllllgGqnnnnlmndoodmmdddmmddoo
.5qnlllGYqllllgGqnnnllmnnoodmmndmmddnnmo
.5qnlllGGqqnnngGqnmlllddnnoodmnmommddmmmo
.5nnnnnnGq5nnnngGqmllddodnnddodmoodoodmmo
.5nnmnnnn5dnnnngGqllldoddddmdoodoooo.oommo
..5mmmmddnnnnmmggqllnddddddmo..ooo.....omoo
..ommmddlmnmmmmddllndddddddo............omo
...ommolnnmmdddddhlnodddddo.............oomo
....oolnnmmmmoooohldddddoo...............ooo
.....dlnmoommmoodlldddoo...................oo
....dlldo.oommo..ddooo.....................ooo
...5nnd....oooo.............................oo
...5n5.....oo................................oo
..oo5......oo................................oo
..oo.......o..................................o
.ooo.......o..................................oo
.oo........o
.oo
oo
o
o
"""),
    6: (5, 24, """
................dddd..................ooo
...............dllll38odd............odmmo
.............38qlllGYoolldd..........odmmmo..d
............3YqllllGYqlnllldoooo....odmmmmmodld
..........23YqllllGYqlllnnllooddo...ommmmmomllldo
.........2GYqlllllGYqllnnnnldddoo...ommdhhmnnnnn5
.......ddlGYqllllGYqlllnnnnldmmddo.ooddmhmnnmmmmn5
......dllGYqlllllGYqlllnnnnmmmdddd5ddmdhnnnmmhmmmmo
.....dlllGYqlllllGYqllnnnnmmmdmoddndddmhmnndohhhdmmo
.....7lllGYqlllllGYqlnnnnnmmddnmodnldddnmmmodohhhdmmoo
....7glllGYqllllGYqllnnnnlmoddnodlllllnmmdomoommhhdmmo
....7glllGYqllllGYqln55nnlmddloonllhlllmddmllmmmmhhmmo
....5qlllGYqllllGYqn5nnnlmmdllodnllhllnn5nnnlmdmmmGhoo
....5qlllGYqllllGYqddnnmmmddllddnnlllln5nlnmnnodmmhGhm
....5nllll38mmlngGq5nnmmmdddlln5nnlllldnlnnmmnndmnnGhm
....5nmlllllmmnngGqnnlmlnddomnnddmnnddnnmmnn5nn5mmnnhm
....ommnnnnnn5nnnnnllmmnlddmnlldddmddonmmmnnnd5.ommmmo
....oddlnnddnooddmmlmdddnnoddnnmoddddommmmmnn5...oommo
.....dlllnddnnommmllddddmnddodmmdmnmmooooodnn5....ommo
.....dlnndmmmmmmmmlldddoomdddoddmdnmdmo...odn5.....omo
....dlnm5odmdddddllldoddddmdoooododddo.....5nn5.....oo
...dllmo..oooddodhlodddddooo...oooooo......omn5......o
..dlnmo.....ooooohmooooooo.......oo........ommn5.....o
..dn5o........oonm.........................mhmn5.....o
.dld..........oon5.........................mhndo
.dld..........5n5..........................om5do
.od...........5n5..........................o..oo
oo............ooo.............................oo
oo...........omo
o............omo
o............oo
.............oo
.............oo
"""),
    7: (3, 24, """
.................dddd..................oo
................dllll38ddd............oomoo
.............38dllllGYqllld5...o......ommmdoddd
............3YqllllGYqlllnlndooo......ommmddllld
............3YqllllGYqlllnnnldodo....ommdddnlnnn5
...........3YqllllGYqllllnnnlndmmo...ommhhnnnnmn5
..........3YqlllllGYqllllnnnmnndmo..odddhmnnm5omm5
.........2GYqllllGYqllllnnnnmmmddo..oddqqnmmo..omn5
........dlGYqllllGYqllllnnnnmmddooooddd5nnn5....5nn5
.......dlGYqlllllGYqlllnnnnmmmlooooddddnmmn5.....5nn5
.....odllGYqlllllGYqmmnnnnnmmldomlllnnddmo5oooo...5nmo
....ooqnlGYqllllGYqmlnnnnnmolddmllllllnmdonmmm5....5mo
....5qnnlGYqmmllGYqlnnnnnmmmlddnllllllnmonnmmmn5....oo
....5qnnl2llllmllnnnn5nnmmomln5nnllllnn5nnnnnmmn5...oo
....5qnndlllllmmnnnnn5nmmmodnnomnnllln5nnnnmnmdmo....o
....ommdnnlmmddd5nnndommmmdddmmdnnnmmdnnnmmmddmdo....o
....oddllnnnddoonnnnmmmmmddddndommddmonnmmdmmoodo....o
.....5nlnmdnndoonmmmmmmdnddmmnnoomodmommmddmmnoddo
.....5nmmddmmoomlmmmmmddnnmmommdommdnoddooodmnnddo
....5nnmodddmmmllmmddddddomdoddmodmdnmoo...omnmddo
...5nnmo.ooddnlldddddddooddooooddoddnmo.....5nnmoo
..5nnmo....oonndoodddddddoo...ooooodmo......5nnmdo
..5nmo......5nmo.oooooooo..........oodo......dllddo
.5nn5.......omo.....................odo......dlloo
.5n5........oo......................ooo.......dloo
.o5........ooo.......................oo.......dld
ooo.........o........................oo.......5n5
oo............................................5n5
oo.............................................5o
o..............................................oo
o..............................................oo
...............................................o
"""),
    8: (11, 32, """
............5dddddoo
........d238qllllloodddd
.......dlGYqlllllGYqlllld
......dlGYqlllllGYqllnllld
.....dllGYqlllllGYqllnnllldo.o......oo
....dllGYqlllllGYqlllnnllllooo.....ommo
...dlllGYqlllllGYqlllnnnllmmooo...odmmmo
..dlllGYqlllllGYqlllnnnnnnmmooo...oodmmmoo
.dllllGYqlllllGYqlllnnnnmmooooo55ooodddlmmo
.7llllGYqllllGYqlllnnnnmmmoooooqqodddhlmmmmo
7gllllGYqllllGYqllnnnnnmmdmloooddodddhmdoodmo
7gllllGYqllllGYqlnnnnnmmodlloollllddhhdoddnnoo
7gllllGYqllllGGqnnnnnnmmdlloolllllldmdddllmnmo
5qllllGYqllllgGqnnnnnmmdmldonnlllllndmnlnnmmmo
5qqlllGYqllllgGqnnnnmmmdnlldnnnllnnmmnnnnmmdmmo
5qnlllgGqllnngGqnnnmmmdomnldnnnnnnmmmnnnlnmmdmo
ooqnnngGqnnnngGqmmmmmdodmnnn5nnnnmmmmmnnnlnnnmmo
.5nmmnngGqnnngGqmmmdmmddmdnnodmmddmmmmnnnnnnmdmo
..5mmmngGqnnnmmmmmdmmmmddmnnodddodddodmmmnmnndmo
...ommmdmmmmmmmmddoddodmnmmnmodnooddooddmonmhdmo
....odddddddmmmdmnnnnnnnnmomndmnmmooooooddoohmdo
.....oooddddmdmnnnmmnmmmmooomdmnmoo.....odoom.oo
........ooodoodddddddddoooooooo5oo.......odo...o
...........o..ooooooooo...................oo
"""),
    9: (9, 32, """
.............dddddd5
...........38llllllq5dd
.........23YqlllllGYqlldd
......dd2GYqlllllGYqllllldo
.....dllGYqllllllGYqlllnlld...o
....dllGYqllllllGYqllllnllld5oo......o
....dllGYqlllllGYqlllllnnllnnddo....omo
....dllGYqlllllGYqllllnnnllnnddo...odmmo
....dlGYqlllllGYqlllllnnnmnndoooo.ommdmo
...dllGYqlllllGYqllllnnnnmnddooooodmmddm5
..dlllGYqlllllGYqlllnnnnnmmoooooddddddlnn5.o55
.odlllGYqllllGYqllllnnnnmmmnnmmlllndolmmddodnn5
o7.dllGYqllllGYqlllnnnnmmmllmmlllllndddddodnnnn5
7g7lllGYqllllgGqlnnnnnmmmnlmdlllllllnodddnnnddmmo
7gqnllGYqllllgGqnnnnnnmmdnlndllllnnnmomllnnmddmmmo
5qqnllgGqllllgGqnnnnmmmdomnn5nnllnnndmllnnnmdnmmmo
ooqmmllgGqllngGqnnnmmmddommmmdnnnnndmnnnnnnnnmhmdmo
.5nnmmngGqnnnngGqmmmmdododmmddmnmddollllnnnndohhdmo
..5mmmmngGqnnnnmmmmddoddodnmdddmooommmmnnnnmmdhmomo
...ommmmmGqdmmmmmmdodooddnnnmoomddmdmmmomnnmmdm..omo
....ommmmmddommmmmmnnlllnnnmmmdmmomdooooommmmdo..omo
.....ooomdmdmmommmmdmmmmmmoommdmmodoo...ooommoo...oo
........oooddooooooodooooooooooooooo.......oooo....o
...........ooooooooooooo.....................oo
"""),
}
_PARTS = K.parts(POSES)


def draw(anim, i):
    return K.draw(_PARTS, CENTRES, anim, i)
