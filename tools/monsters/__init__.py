"""The monsters drawn one by one: each module here draws one creature with
its own routine and poses (see tools/monster_kit.py for what they share).

Run from the repository root:
  python3 tools/monsters/__init__.py [name ...]        writes the sheets
  python3 tools/monsters/__init__.py --preview DIR name  zoomed previews
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import monster_kit as K  # noqa: E402

NAMES = ["ghost", "giant_spider", "web_spider", "carrion_bat", "shore_crab", "marsh_toad", "magma_slime", "ember_wisp", "void_eye", "cinder_imp", "bone_archer", "rot_cultist", "dune_mummy", "rotten_corpse", "matron", "masked_noble", "ash_wraith", "dire_boar", "thorn_stalker", "void_stalker", "bog_lurker", "spore_shambler", "veinheart", "crimson_fiend", "storm_harpy", "crag_golem", "frost_troll", "treant", "heartsworn_knight",
         # Drawn by hand from the user's creature references (look only, nothing copied).
         "sheep",
         # Redrawn on the shared skeletons (biped.py, spider_body.py, goblin_body.py).
         "goblin", "goblin_raider", "goblin_chief", "risen_dead", "bound_archer", "familiar",
         "bog_slime"]

# The shore crab and marsh toad: their sheets come from
# tools/generate_animals.py, which the full art run writes after this. They
# stay listed (so no other tool draws them as rigs or back views) but are
# not written here. (The spiders are drawn here again, from the side and a
# little above like everything else: spider_body.py.)
NOT_WRITTEN = ["shore_crab", "marsh_toad"]


def load(name):
    return importlib.import_module("monsters." + name)


def main(argv):
    if argv[:1] == ["--preview"]:
        out = argv[1]
        for name in argv[2:]:
            m = load(name)
            K.preview(name, m.draw, m.ANIMS, os.path.join(out, name + "_preview.png"), m.SIZE)
        return
    for name in NAMES:
        if (argv and name not in argv) or name in NOT_WRITTEN:
            continue
        m = load(name)
        K.save(name, m.draw, m.ANIMS, m.SIZE)
        print("drawn:", name)


if __name__ == "__main__":
    main(sys.argv[1:])
