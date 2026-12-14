"""Run a background-removal model on each piece's box of the target picture
and keep its raw mask in tools/refkit/masks/<name>.png, so cutting the
pieces again never needs the model.

    pip install "rembg[cpu]"
    python3 tools/refkit/model_masks.py [names...]

Each piece runs in its own process (the larger model holds on to memory).
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import PIECES, REF  # noqa: E402


def one(name):
    from PIL import Image
    from rembg import new_session, remove
    p = PIECES[name]
    x0, y0, x1, y1 = p["box"]
    ref = Image.open(REF).convert("RGB")
    out = remove(ref.crop((x0, y0, x1, y1)), session=new_session(p.get("model", "birefnet-general-lite")))
    out.getchannel("A").save(os.path.join(HERE, "masks", name + ".png"))


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--one":
        one(sys.argv[2])
        sys.exit()
    names = sys.argv[1:] or list(PIECES)
    for n in names:
        if PIECES[n].get("model") == "none":
            continue
        r = subprocess.run([sys.executable, __file__, "--one", n], capture_output=True, text=True)
        print(n, "ok" if r.returncode == 0 else "FAILED\n" + r.stderr[-800:])
