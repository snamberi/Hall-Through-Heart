"""Each race its own body, drawn pixel by pixel on the shared frame plan.

Every race keeps the people's skeleton (head box, shoulders, hips, the leg
rows of its height), so hair, hats and armour sit on it as they do on a
human. What changes is what is drawn on that skeleton:

  human       round head and ears, tunic, belt and boots
  elf         narrow face to a pointed chin, slanted eyes; a sash across a
              long robe-tunic flaring at the hem; soft pointed boots
  dwarf       square head, heavy brow, a big bulb nose; a double belt with
              a great buckle; leather bracers; broad iron-capped boots
  orc         a heavy jaw wider than the skull, tusks thrust up from the
              underbite, a brow ridge; bare chest and arms, a harness and a
              loincloth; fur-cuffed boots
  goblin      a bulging skull, a hooked nose, a toothy grin; a ragged,
              patched tunic; bare arms; bare clawed feet
  slime       a glossy dome that sags and drips onto its tunic; legs of goo
              and a puddle under them
  undead      a skull: hollow sockets, a nose hole, bare teeth; a torn
              shroud with ribs showing; bone fingers; one leg bare bone
  demonkin    an angular face, brows in a V, fangs; claws; goat shins and
              cloven hooves
  beastkin    a fox's muzzle and black nose, cheek ruffs; a white chest
              ruff; claws; paws
  lizardfolk  a wide flat head with brow bumps and a long mouth, scale
              dots; a bare scaled chest with belly plates; claws; clawed feet
  fairy       big shining eyes, rosy cheeks; a petal skirt; bare legs and
              petal slippers
  stoneborn   a block of a head, cracked, moss on top; a bare stone body
              with boulder shoulders and moss; stone fists and block feet
  vampire     a thin face, arched brows, red lips and fangs; a tall stiff
              collar lined in red; a coat over a white shirt and cravat;
              pointed shoes
  merfolk     gill slits and scale glints; a shell belt; fins on the
              forearms; webbed fingers; finned feet

Skull maps are 18 wide from x 13 (one column more each side than the old
16, for ears), eyes always at columns 6 and 11 on rows 7-8 so the eye layer
finds them. Rows past 13 hang over the torso (drips, a chin).
"""
import re

# Fixed colours the races add (not recoloured by the game).
COLOURS = {
    "i": "f0e6c8", "I": "c8b890",       # ivory: tusks, teeth, claws, bone
    "x": "2a1820",                      # a hollow: sockets, nose hole, mouth
    "m": "6a9a3a", "M": "46702a",       # moss
    "H": "3a2c2c", "D": "5e4a46",       # hoof
    "v": "a0202e", "V": "6a1420",       # red lining, lips
    "a": "f0fff8",                      # gloss
    "r": "f0889c",                      # blush
    "F": "8a6a48",                      # fur cuff
    "W": "f4f0e8",                      # white fur, shirt
    "E": "e8d8b0",                      # shell
}

SKULLS = {
    "human": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        "ohSSSSeSSSSeSSssko",
        "ohSSSSeSSSSeSSssko",
        ".oSSSSSSSsSSSssso.",
        "..oSSSSSSSSSssso..",
        "...oosSSSSsssoo...",
        ".....oooooooo.....",
    ],
    "elf": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSeeSSSSeeSsso.",
        ".oSSSSeSSSSeSSsso.",
        "..oSSSSSSSSSSsso..",
        "...oSSSSSSSSsso...",
        "....ooSSSSssoo....",
        "......oooooo......",
    ],
    "dwarf": [
        "....oooooooooo....",
        "..ooSSSSSSSSSSoo..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        "ohSSkkkSSSSkkkssko",
        "ohSSSSeSSSSeSSssko",
        ".oSSSSekSskeSssso.",
        ".oShSSkSSsskShsso.",
        ".oSSSSSksskSSssso.",
        "..oSSSSSSSSSSsso..",
        "...oooooooooooo...",
    ],
    "orc": [
        "......oooooo......",
        "....ooSSSSSSoo....",
        "...oSSSSSSSSSso...",
        "..oSSSSSSSSSSsso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".okkkkkSSSSkkkkko.",
        "ohSSSSeSSSSeSSssko",
        "ohSSSSeSSSSeSSssko",
        ".oSiSSSSkkSSSiSso.",
        "oSSiSSSSSSSSSiSsso",
        "oSSSkkkkkkkkkSssso",
        ".oooooooooooooooo.",
    ],
    "goblin": [
        "....oooooooooo....",
        "..ooSSSSSSSSSSoo..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        "oSSSSSSSSSSSSSssso",
        "oSSSSSSSSSSSSSssso",
        "oSSSSkkSSSSkkSssso",
        "oSSSSSeSSSSeSSssso",
        ".oSSSSeShSSeSSsso.",
        ".oSSSSSSSkSSSssso.",
        "..oSkixixixkSsso..",
        "...oSSSSSSSsso....",
        ".....ooooooo......",
    ],
    "slime": [
        ".....oooooooo.....",
        "...ooSSaaSSSSoo...",
        "..oSSaSSSSSSSSso..",
        ".oSSaSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".oSSSSSSkkSSSssso.",
        "oSSSSSSSSSSSSssso.",
        "oSSSSSSSSSSSsssso.",
        ".oSSoooooooosSoo..",
        "..oSo......oso....",
        "...o........o.....",
    ],
    "undead": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSxxSSSSxxSsso.",
        ".oSSSxxSSSSxxSsso.",
        ".oSSSxeSSSSexSsso.",
        ".oSSSSSSxxSSSssso.",
        "..okSSSSSSSSkso...",
        "...oikikikikio....",
        "....ooooooooo.....",
    ],
    "demonkin": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSkkSSSSSSkksso.",
        ".oSSSkeSSSSekSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".ohSSSSSSSSSShso..",
        "..oSSSikkkkiSso...",
        "...ooSSSSSSsoo....",
        ".....oooooooo.....",
    ],
    "beastkin": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSeeSSSSeeSsso.",
        ".oSSSSeSSSSeSSsso.",
        "oSSSSSWWxxWWSSssso",
        "oSoSSSWWWWWWSsoso.",
        "..oSSSSWWWWSSso...",
        "...ooooooooooo....",
    ],
    "lizardfolk": [
        ".....oooooooo.....",
        "...ooSShSSShSoo...",
        "..oShSSSShSSSsso..",
        ".oSSSShSSSShSSsso.",
        ".oShSSSSSSSSShsso.",
        ".oSSSSSSSSSSSSsso.",
        "okkSSkSSSSSSkSskko",
        "oSSSSkeSSSSekSssso",
        "oSSSSSeSSSSeSSssso",
        ".oSSSSSkSSkSSssso.",
        ".oSSSSSSSSSSSSsso.",
        ".okkkkkkkkkkkkkko.",
        "..ooSSSSSSSSssoo..",
        "....oooooooooo....",
    ],
    "fairy": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSweSSSSweSsso.",
        ".oSSSeeSSSSeeSsso.",
        ".oSrSSSSSSSSrSsso.",
        "..oSSSSSkkSSSsso..",
        "...oosSSSSsssoo...",
        ".....oooooooo.....",
    ],
    "stoneborn": [
        "..oooooooooooooo..",
        ".oSSSSSSSmmMSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSkSSSSSSSSsso.",
        ".oSSSSkSSSSSSksso.",
        ".oSSSSSkSSSSkSsso.",
        ".okkkkkkSSkkkkkko.",
        ".oSSSSeSSSSeSSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".oSSSSSSkkSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSkkkkkkkkkkkkso.",
        ".oooooooooooooooo.",
    ],
    "vampire": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSkkSSSSkkSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".oSSSSeSSSSeSSsso.",
        ".oShSSSSSSSSShso..",
        "..oSSSSSvvSSSso...",
        "...oSSSiSSiSsso...",
        ".....oooooooo.....",
    ],
    "merfolk": [
        ".....oooooooo.....",
        "...ooSSSSSSSSoo...",
        "..oSSSSSSSSSSSso..",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oSSSSSSSSSSSSsso.",
        ".oShSSSSSSSSShsso.",
        ".ohShSeSSSSeShsso.",
        ".oSSSSeSSSSeSSsso.",
        ".okSSSSSSSSSSksso.",
        ".okSSSSkkSSSSkso..",
        "..okSSSSSSSSksso..",
        "....oooooooooo....",
    ],
}
SKULL_X, SKULL_Y = 13, 12
# What a face is made of: from behind these become plain skin.
FACE_CHARS = set("exiIwWvrka")


def check():
    for race, rows in SKULLS.items():
        for n, row in enumerate(rows):
            assert len(row) == 18, (race, n, len(row), row)
        if race not in ("undead",):
            assert rows[8][6] == "e" and rows[8][11] == "e", (race, rows[8])


def skull_back(rows):
    """The head from behind: its outline kept, its face skin."""
    out = []
    for row in rows:
        out.append("".join("S" if ch in FACE_CHARS and ch != "k" else ("S" if ch == "k" else ch) for ch in row))
    return out


# ------------------------------------------------------------ the torso
def _sub(rows, r, c, ch):
    if 0 <= r < len(rows) and 0 <= c < len(rows[r]) and rows[r][c] not in ".":
        rows[r] = rows[r][:c] + ch + rows[r][c + 1:]


def _bare(rows, pec=True):
    """Above the belt the skin shows: tunic tones turned to skin."""
    table = {"T": "S", "t": "s", "f": "S", "u": "s"}
    for r in range(1, 5):
        rows[r] = "".join(table.get(ch, ch) for ch in rows[r])
    if pec:
        w = len(rows[0])
        for c in range(2, w - 2):
            if c not in (w // 2 - 1, w // 2):
                _sub(rows, 3, c, "h" if c < w // 2 else "k")
    return rows


def _harness(rows):
    """A leather strap from the left shoulder down to the right hip."""
    w = len(rows[0])
    for r in range(1, 5):
        c = 1 + (r - 1) * (w - 3) // 4
        _sub(rows, r, c, "L")
        _sub(rows, r, c + 1, "l")
    return rows


def _sash(rows):
    """A sash across the body, left shoulder to right hip, over the belt."""
    w = len(rows[0])
    for r in range(1, 6):
        c = 1 + (r - 1) * (w - 4) // 4
        _sub(rows, r, c, "L")
        _sub(rows, r, c + 1, "L")
        _sub(rows, r, c + 2, "l")
    # No buckle: the belt is cloth.
    rows[5] = rows[5].replace("G", "T").replace("g", "t")
    return rows


def _flare(rows):
    """The skirt and hem a pixel wider each side: a robe."""
    out = ["." + row + "." for row in rows]
    for r in (6, 7):
        row = list(out[r])
        row[0], row[1] = "o", row[2] if row[2] != "o" else "T"
        row[-1], row[-2] = "o", row[-3] if row[-3] != "o" else "t"
        row[1] = "T" if r == 6 else "u"
        row[-2] = "t" if r == 6 else "u"
        out[r] = "".join(row)
    out[8] = "o" * len(out[8])
    return out, -1


def _jagged(rows):
    """A torn hem: every other pixel of it gone."""
    w = len(rows[0])
    hem = list(rows[7])
    low = list(rows[8])
    for c in range(1, w - 1):
        if c % 2 == 0:
            hem[c] = "o"
            low[c] = "."
    rows[7], rows[8] = "".join(hem), "".join(low)
    return rows


def _patch(rows):
    _sub(rows, 2, 2, "L")
    _sub(rows, 2, 3, "l")
    _sub(rows, 3, 2, "l")
    _sub(rows, 3, 3, "L")
    return rows


def _heavy_belt(rows):
    """A second belt row and a buckle twice the size."""
    w = len(rows[0])
    rows[4] = rows[4][0] + "L" * (w - 4) + "l" + rows[4][-2:] if w > 4 else rows[4]
    rows[4] = rows[4][:w - 1] + "o"
    mid = w // 2
    for r in (4, 5):
        _sub(rows, r, mid - 1, "G")
        _sub(rows, r, mid, "g")
    return rows


def _ribs(rows):
    """A hole torn in the shroud, ribs across it."""
    w = len(rows[0])
    for r in (1, 2, 3):
        for c in range(3, w - 3):
            _sub(rows, r, c, "S" if r % 2 == 0 and c != w // 2 else "x")
    for c in range(3, w - 3):
        _sub(rows, 2, c, "S")
    _sub(rows, 1, w // 2 - 1, "S")
    _sub(rows, 3, w // 2 - 1, "S")
    return _jagged(rows)


def _chest_ruff(rows):
    """White fur spilling over the collar."""
    w = len(rows[0])
    mid = w // 2
    for c in range(mid - 2, mid + 2):
        _sub(rows, 1, c, "W")
    _sub(rows, 2, mid - 1, "W")
    _sub(rows, 2, mid, "W")
    return rows


def _scaled(rows):
    """Bare scales: a pale belly of plates, scale dots up the sides; a
    leather strap and loincloth."""
    w = len(rows[0])
    mid = w // 2
    for r in range(1, 5):
        cells = list(rows[r])
        for c in range(1, w - 1):
            if cells[c] in "Ttfu":
                if mid - 2 <= c <= mid + 1:
                    cells[c] = "h" if r % 2 == 0 else "S"
                else:
                    cells[c] = "k" if (c + r) % 3 == 0 else ("s" if c > mid else "S")
        rows[r] = "".join(cells)
    return rows


def _petals(rows):
    """A skirt of petals: the hem flares and ends in points."""
    out, shift = _flare(rows)
    w = len(out[0])
    hem = list(out[7])
    low = list(out[8])
    for c in range(w):
        if c % 2 == 1:
            low[c] = "o" if hem[c] != "." else "."
            hem[c] = "T" if c < w // 2 else "t"
        else:
            hem[c] = "o"
            low[c] = "."
    out[7], out[8] = "".join(hem), "".join(low)
    return out, shift


def _stone(rows):
    """Bare stone: cracks across it, moss at the shoulders."""
    rows = _bare(rows, pec=False)
    w = len(rows[0])
    for r, c in ((1, 2), (2, 3), (3, 3), (4, 4), (2, w - 4), (3, w - 5)):
        _sub(rows, r, c, "k")
    _sub(rows, 1, 1, "m")
    _sub(rows, 1, w - 2, "M")
    _sub(rows, 1, w - 3, "m")
    return rows


def _coat(rows):
    """A coat open over a white shirt, a red cravat at the throat, buttons."""
    w = len(rows[0])
    mid = w // 2
    for r in range(1, 5):
        _sub(rows, r, mid - 1, "W")
        _sub(rows, r, mid, "W")
    _sub(rows, 1, mid - 1, "v")
    _sub(rows, 1, mid, "V")
    _sub(rows, 2, mid - 1, "v")
    for r in (2, 3):
        _sub(rows, r, mid - 2, "G")
    rows[5] = rows[5].replace("G", "L").replace("g", "l")
    return rows


def _drips(rows):
    """Goo run down from the head over the collar."""
    w = len(rows[0])
    for r in (1, 2):
        _sub(rows, r, 3, "S" if r == 1 else "s")
    _sub(rows, 1, w - 4, "s")
    return rows


def _shell_belt(rows):
    w = len(rows[0])
    mid = w // 2
    cells = list(rows[5])
    for c in range(1, w - 1):
        if cells[c] in "LlGg":
            cells[c] = "E" if c % 2 else "L"
    cells[mid - 1] = "a"
    rows[5] = "".join(cells)
    return rows


def _loin(rows):
    return rows


TORSO = {
    "human": [],
    "elf": [_sash, _flare],
    "dwarf": [_heavy_belt],
    "orc": [_bare, _harness],
    "goblin": [_patch, _jagged],
    "slime": [_drips],
    "undead": [_ribs],
    "demonkin": [],
    "beastkin": [_chest_ruff],
    "lizardfolk": [_scaled, _harness],
    "fairy": [_petals],
    "stoneborn": [_stone],
    "vampire": [_coat],
    "merfolk": [_shell_belt],
}


def torso(race, rows):
    """The race's torso from the build's own: (rows, x shift)."""
    rows = list(rows)
    shift = 0
    for step in TORSO.get(race, []):
        result = step(rows)
        if isinstance(result, tuple):
            rows, more = result
            shift += more
        else:
            rows = result
    return rows, shift


# ------------------------------------------------------------ the arms
# Sleeves to skin where the arms are bare; what the wrist wears.
ARM_SUB = {
    "orc": {"T": "S", "t": "s", "u": "L"},
    "goblin": {"T": "S", "t": "s", "u": "S"},          # bare arms
    "undead": {"T": "S", "t": "k", "u": "k"},          # bare bone, shadowed
    "slime": {"T": "S", "t": "s", "u": "s"},           # arms of goo
    "merfolk": {"T": "S", "t": "h", "u": "k"},         # bare scaled arms
    "fairy": {"T": "S", "t": "s", "u": "S"},           # a sleeveless petal dress
    "demonkin": {"u": "v"},                            # red cuffs
    "lizardfolk": {"T": "S", "t": "s", "u": "k"},
    "stoneborn": {"T": "S", "t": "s", "u": "k"},
    "dwarf": {"u": "L"},
    "beastkin": {"u": "W"},
    "vampire": {"u": "W"},
    "elf": {"u": "L"},
}
# Claws on the fingertips: their colour.
CLAWS = {"demonkin": "x", "beastkin": "i", "lizardfolk": "i", "goblin": "i", "undead": "S", "vampire": "v"}


def arm(race, rows, anchor, hand_cells_only=False):
    sub = ARM_SUB.get(race, {})
    rows = ["".join(sub.get(ch, ch) for ch in row) for row in rows]
    claw = CLAWS.get(race)
    if claw:
        hands = [(c, r) for r, row in enumerate(rows) for c, ch in enumerate(row) if ch in "Ss"]
        # The fingertips: the skin farthest from the shoulder, inside the
        # outline, turned to claw.
        far = max(abs(c - anchor[0]) + abs(r - anchor[1]) for c, r in hands) if hands else 0
        out = [list(row) for row in rows]
        for c, r in hands:
            if abs(c - anchor[0]) + abs(r - anchor[1]) == far:
                out[r][c] = claw
        rows = ["".join(row) for row in out]
    return rows


# ------------------------------------------------------------ legs and feet
FEET = {
    "elf": ["oLo..", "oLlo.", "oLllo", "ooooo"],
    "dwarf": ["occcco", "oBBBbo", "oGGbbo", "oooooo"],
    "orc": ["oFFFo", "oBBbo", "oBbbo", "ooooo"],
    "goblin": [".oSo.", "oSsso", "oiSio", ".ooo."],
    "slime": ["oSSso", "oSSso", "oSsso", ".ooo."],
    "demonkin": [".oHo.", "oDHHo", "oDHHo", "oHoHo"],
    "beastkin": [".oSo.", "oSSso", "oiSio", ".ooo."],
    "lizardfolk": [".oSo.", "oSkso", "oiSio", ".ooo."],
    "fairy": ["oSo..", "oTo..", "oTto.", "oooo."],
    "stoneborn": ["oSSso", "oSkso", "oSsso", "ooooo"],
    "vampire": ["oBo..", "oBbo.", "oBbbo", "oooooo"],
    "merfolk": ["oSso.", "oSsso", "oSsko", "okoko"],
}


def trouser_row(race, index, n, side):
    """A row of one leg (4 wide) for this race, or None for the usual."""
    last = index == n - 1
    if race == "slime":
        return "oSso"
    if race == "fairy":
        return "oSso"
    if race == "stoneborn":
        return "oSko" if index % 2 else "oSso"
    if race == "lizardfolk":
        return "oSko" if index % 2 else "oSso"
    if race == "undead" and side == "r" and index >= n // 2:
        return ".oSo"
    if race == "demonkin" and index >= n // 2:
        # Goat legs: dark shaggy shins down to the hooves.
        return "oDHo"
    if race == "merfolk" and index >= n - 1:
        return "ohko"
    return None


def puddle(bx):
    """The slime's puddle under its feet."""
    out = {}
    for c in range(16, 28):
        out[(c + bx, 40)] = "o"
    for c in range(15, 29):
        out[(c + bx, 41)] = "o" if c in (15, 28) else "s"
    for c in range(16, 28):
        out[(c + bx, 42)] = "o"
    return out


# ------------------------------------------------------------ extras
def collar(hx, hy):
    """The vampire's tall collar, rising behind the head on both sides."""
    wing = [
        "o.....",
        "Vo....",
        "Vvo...",
        "Vvvo..",
        "oVvvo.",
        ".oVvvo",
        "..oVvo",
        "...ooo",
    ]
    out = {}
    for r, row in enumerate(wing):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            x, y = 10 + c + hx, 17 + r + hy
            out[(x, y)] = ch
            out[(43 - x + 2 * hx, y)] = ch
    return out


def boulders(x0, w, y0):
    """Stone shoulders: a boulder over each shoulder joint."""
    rock = [".ooo.", "oSmSo", "oSsko", ".ooo."]
    out = {}
    for r, row in enumerate(rock):
        for c, ch in enumerate(row):
            if ch == ".":
                continue
            out[(x0 - 3 + c, y0 - 1 + r)] = ch
            out[(x0 + w - 2 + (4 - c), y0 - 1 + r)] = {"S": "s", "s": "k", "m": "M"}.get(ch, ch)
    return out


def fins(pose, ox, oy, side):
    """Merfolk: a fin off the outer forearm of a hanging arm."""
    if pose != "down":
        return {}
    c = ox - 1 if side == "l" else ox + 4
    return {(c, oy + 3): "o", (c, oy + 4): "h", (c, oy + 5): "o"}


# ------------------------------------------------------------ the races' figures
def pools(appearance_gd):
    """(height, build) pairs each race's designs can be born with, read from
    scripts/player/appearance.gd so the sheets never drift from the game."""
    src = open(appearance_gd).read()
    looks = {}
    for m in re.finditer(r'"(\w+)": \{"name": "[^"]*", "text": "[^"]*",\s*"look": \{([^}]*)\}', src):
        looks[m.group(1)] = {k: int(v) for k, v in re.findall(r'"(\w+)": (\d+)', m.group(2))}
    block = re.search(r"const DESIGN_POOLS := \{(.*?)\n\}", src, re.S).group(1)
    out = {}
    for m in re.finditer(r'"(\w+)": \{([^\n]*)\},?\n', block + "\n"):
        race, body = m.group(1), m.group(2)
        hs = re.search(r'"height": \[([^\]]*)\]', body)
        bs = re.search(r'"build": \[([^\]]*)\]', body)
        born = looks.get(race, {})
        heights = [int(v) for v in hs.group(1).split(",")] if hs else [born.get("height", 2)]
        builds = [int(v) for v in bs.group(1).split(",")] if bs else [born.get("build", 1)]
        pairs = {(h, b) for h in heights for b in builds}
        pairs.add((born.get("height", 2), born.get("build", 1)))
        out[race] = pairs
    # An evolution may make a race taller or broader for good.
    evo = open(appearance_gd.replace("player/appearance.gd", "progression/evolution_db.gd")).read()
    blocks = re.split(r'\n\t"(\w+)": \[', evo)
    for race, body in zip(blocks[1::2], blocks[2::2]):
        if race not in out:
            continue
        for look in re.findall(r'"look": \{([^}]*)\}', body):
            h = re.search(r'"height": (\d+)', look)
            b = re.search(r'"build": (\d+)', look)
            if not (h or b):
                continue
            for (h0, b0) in list(out[race]):
                out[race].add((int(h.group(1)) if h else h0, int(b.group(1)) if b else b0))
    return {race: sorted(pairs) for race, pairs in out.items()}


check()
