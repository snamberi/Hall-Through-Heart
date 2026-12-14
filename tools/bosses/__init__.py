"""The bosses' own sheets, each drawn at its own size by its own module
(tools/bosses/<id>.py: SIZE, G, ROWS, ANIMS and draw(p)).

Run from the repository root:
  python3 tools/bosses/__init__.py [id ...]                writes the sheets
  python3 tools/bosses/__init__.py --preview DIR id [rows]  zoomed previews
"""
import importlib
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bosses import kit  # noqa: E402

NAMES = ["hollow_king", "sword_keeper", "sunless_prophet", "pale_matron", "frostwarden", "rime_colossus", "elder_grove", "corpse_of_roots"]


def load(name):
    return importlib.import_module("bosses." + name)


def main(argv):
    if argv[:1] == ["--preview"]:
        out, name = argv[1], argv[2]
        m = load(name)
        only = argv[3].split(",") if len(argv) > 3 else None
        kit.preview(m.draw, m.ANIMS, m.ROWS, m.SIZE, os.path.join(out, name + "_preview.png"), only=only)
        return
    for name in NAMES:
        if argv and name not in argv:
            continue
        m = load(name)
        print("drawn:", kit.save(name, m.draw, m.ANIMS, m.ROWS, m.SIZE, getattr(m, "BUDGET", kit.BUDGET)))


if __name__ == "__main__":
    main(sys.argv[1:])
