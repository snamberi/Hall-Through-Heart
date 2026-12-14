"""Show a hand-drawn sprite beside the object it copies from the picture.

    python3 tools/refkit/compare.py SPRITE.png NAME CUTS_DIR OUT.png [zoom]

CUTS_DIR is where cut.py wrote the guides (default build/refkit/). Send
OUT.png to the user each time an object is finished.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from redraw import compare  # noqa: E402

if __name__ == "__main__":
    sprite = Image.open(sys.argv[1]).convert("RGBA")
    z = int(sys.argv[5]) if len(sys.argv) > 5 else 6
    compare(sys.argv[2], sprite, sys.argv[3], z).save(sys.argv[4])
