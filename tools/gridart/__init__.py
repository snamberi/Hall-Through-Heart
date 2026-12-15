"""Grid-authored enemy sheets (the hth-pixel-art-* skills: shapes typed as
pixel rows, 8 colours per sheet, a coloured 1 px outline, light top-left).

Run from the repository root:
  python3 tools/gridart/__init__.py [name ...]          writes the sheets
  python3 tools/gridart/__init__.py --preview DIR name  zoomed previews
tools/monsters/ skips every name here (NOT_WRITTEN).
"""
import importlib
import os
import sys

NAMES = ["goblin", "bog_slime", "frost_wolf", "giant_spider", "web_spider"]


def main(argv):
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from gridart import kit
    if argv[:1] == ["--preview"]:
        for name in argv[2:]:
            m = importlib.import_module("gridart." + name)
            kit.preview(m.draw, m.PALETTE, os.path.join(argv[1], name + "_preview.png"))
        return
    for name in NAMES:
        if argv and name not in argv:
            continue
        m = importlib.import_module("gridart." + name)
        print("drawn:", kit.save(name, m.draw, m.PALETTE))


if __name__ == "__main__":
    main(sys.argv[1:])
