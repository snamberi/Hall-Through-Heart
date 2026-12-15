#!/usr/bin/env python3
"""Brings every monster sheet into the house style, whatever tool drew it
(tools/monsters/ by hand, the rigs of generate_animals.py, generate_goblins.py,
generate_minions.py, generate_predators.py):

- nine rows (EnemyAnimator.ROWS and the pets' rows): the walking-away rows
  were never shown in the game, so they are dropped;
- outlines in a dark tone of the colour they edge, never black: each black
  pixel on the silhouette, and each black seam between two lit parts,
  takes the colour beside it, darkened and cooled (eyes, pupils and glows,
  which sit inside, are left alone);
- no more colours per frame than the creature budget, merged the same way
  on every frame so nothing flickers (animals_own.reduce_sheet).

Running it twice changes nothing. Called by monster_kit.save; run it after
any other monster tool:  python3 tools/monster_restyle.py [name ...]
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
ENEMIES = os.path.join(HERE, "..", "assets", "sprites", "enemies")
ROWS = 9
BUDGET = 22

# Every sheet this tool looks after: the monsters (beasts and birds have
# their own painters, which already work this way).
MONSTERS = ["ash_wraith", "bog_lurker", "bog_slime", "bone_archer", "bound_archer", "carrion_bat", "cinder_imp", "crag_golem",
            "crimson_fiend", "dire_boar", "dune_mummy", "ember_wisp", "familiar", "frost_troll", "frost_wolf", "ghost",
            "giant_spider", "goblin", "goblin_chief", "goblin_raider", "heartsworn_knight", "magma_slime", "marsh_toad",
            "masked_noble", "matron", "risen_dead", "rot_cultist", "rot_hound", "rotten_corpse", "sand_scorpion", "shore_crab",
            "spore_shambler", "storm_harpy", "thorn_stalker", "treant", "veinheart", "void_eye", "void_stalker", "web_spider"]


def _lum(a):
    return 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]


def _shift(a, dy, dx):
    """a moved by (dy, dx), with empty (zero) pixels coming in."""
    out = np.zeros_like(a)
    h, w = a.shape[:2]
    ys, yd = (slice(0, h - dy), slice(dy, h)) if dy >= 0 else (slice(-dy, h), slice(0, h + dy))
    xs, xd = (slice(0, w - dx), slice(dx, w)) if dx >= 0 else (slice(-dx, w), slice(0, w + dx))
    out[yd, xd] = a[ys, xs]
    return out


def ink_of(colour):
    """A dark tone of `colour`, cooled a little, like the ramps' outlines."""
    c = colour.astype(float)
    dark = c * 0.5 * 0.8 + np.array([30.0, 22.0, 40.0]) * 0.2
    return np.clip(dark, 0, 255)


def restyle_frame(a):
    """Recolours black outline and seam pixels of one RGBA frame (in place)."""
    solid = a[..., 3] >= 200
    lum = _lum(a.astype(float))
    black = solid & (lum < 30)
    lit = solid & (lum >= 48)
    dirs = ((0, 1), (0, -1), (1, 0), (-1, 0))
    # The colour beside each pixel, from the lit pixels around it (taking
    # the lightest, which is the material the line edges).
    best = np.zeros(a.shape[:2] + (3,))
    best_l = np.full(a.shape[:2], -1.0)
    near_white = np.zeros(a.shape[:2], bool)
    for dy, dx in dirs:
        nb = _shift(a, dy, dx)
        nb_l = _lum(nb.astype(float))
        nb_lit = _shift(lit.astype(np.uint8), dy, dx).astype(bool)
        take = nb_lit & (nb_l > best_l)
        best[take] = nb[take][:, :3]
        best_l = np.where(take, nb_l, best_l)
        near_white |= nb_lit & (nb_l > 215)
    empty_nb = np.zeros(a.shape[:2], bool)
    for dy, dx in dirs:
        empty_nb |= ~_shift(solid.astype(np.uint8), dy, dx).astype(bool)
    # Silhouette edge: black pixels next to the outside, beside a lit part.
    edge = black & empty_nb & (best_l >= 0)
    # Seams: thin black lines between lit parts (lit on two opposite sides).
    lit_l, lit_r = _shift(lit.astype(np.uint8), 0, 1).astype(bool), _shift(lit.astype(np.uint8), 0, -1).astype(bool)
    lit_u, lit_d = _shift(lit.astype(np.uint8), 1, 0).astype(bool), _shift(lit.astype(np.uint8), -1, 0).astype(bool)
    seam = black & ~empty_nb & ((lit_l & lit_r) | (lit_u & lit_d)) & ~near_white
    fix = edge | seam
    if fix.any():
        a[fix, :3] = ink_of(best[fix]).astype(np.uint8)
    # Edges with no line at all (a glow or a pale rim straight onto the
    # ground): a darker tone of the material just inside, as the checker
    # reads it (a solid pixel two deep).
    lum = _lum(a.astype(float))
    inner_l = np.full(a.shape[:2], -1.0)
    inner_c = np.zeros(a.shape[:2] + (3,))
    for dy, dx in dirs:
        one = _shift(solid.astype(np.uint8), -dy, -dx).astype(bool)
        two = _shift(solid.astype(np.uint8), -2 * dy, -2 * dx).astype(bool)
        nb = _shift(a, -dy, -dx)
        nb_l = _lum(nb.astype(float))
        take = one & two & (nb_l > inner_l)
        inner_c[take] = nb[take][:, :3]
        inner_l = np.where(take, nb_l, inner_l)
    rim = solid & empty_nb & (inner_l >= 0) & (lum > inner_l * 0.92 + 4)
    if rim.any():
        c = inner_c[rim] * 0.6 + np.array([24.0, 18.0, 34.0]) * 0.15
        a[rim, :3] = np.clip(c, 0, 255).astype(np.uint8)
    return a


def restyle_sheet(img, rows=ROWS, budget=BUDGET):
    import animals_own
    img = img.convert("RGBA")
    fw = img.width // 8
    img = img.crop((0, 0, img.width, min(img.height, rows * fw)))
    cells, frames = [], []
    for r in range(img.height // fw):
        for c in range(8):
            box = (c * fw, r * fw, c * fw + fw, r * fw + fw)
            fr = np.array(img.crop(box))
            if not (fr[..., 3] > 0).any():
                continue
            cells.append(box[:2])
            frames.append(fr)
    # Merging colours can lighten an edge again, so line and merge in turn.
    for _ in range(3):
        frames = animals_own.reduce_sheet([Image.fromarray(restyle_frame(np.array(f)), "RGBA") for f in frames], budget)
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    for at, fr in zip(cells, frames):
        out.paste(fr, at)
    return out


def main(names=None):
    """Restyles the named sheets (None: every monster but the grid-drawn
    ones in tools/gridart, whose outlines are typed pixel by pixel; []
    restyles none)."""
    if names is None:
        import gridart
        names = [n for n in MONSTERS if n not in gridart.NAMES]
    for name in names:
        path = os.path.join(ENEMIES, name + ".png")
        if not os.path.exists(path):
            continue
        restyle_sheet(Image.open(path)).save(path)
    print("restyled:", ", ".join(names))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
