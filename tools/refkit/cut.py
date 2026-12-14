"""Cut the pieces listed in pieces.py out of the target picture.

    python3 tools/refkit/cut.py [OUT_DIR] [names...]

Each piece keeps the picture's own pixels; only its background becomes
transparent. Its edge is found by a seeded watershed on darkness: the
picture outlines everything in near-black, so flooding from seeds inside
the piece and seeds in the ground around it, the two floods meet on that
outline.

Seeds inside: the cached model mask (masks/<name>.png, see
model_masks.py), its biggest parts only, plus the `fg` polygons.
Seeds outside: the box's border (except the sides listed in `open`, where
the piece runs off the picture), everything further than `reach` px from
the inside seeds, and the `bg` polygons.
After the watershed, `cut` polygons are removed outright and `patch`
copies picture pixels over places another object hid.

Writes OUT_DIR/<name>.png (default build/refkit/, which git ignores) and
OUT_DIR/pieces.json with each piece's foot point (where it stands) and its
place in the picture.

The cut-outs are GUIDES for drawing, never game art: nothing this tool
writes goes into assets/. See .claude/skills/hth-dusk-forest-style.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage.segmentation import watershed

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pieces import PIECES, REF, ROOT  # noqa: E402


def poly_mask(shape, polys, x0, y0):
    im = Image.new("L", (shape[1], shape[0]), 0)
    d = ImageDraw.Draw(im)
    for pts in polys:
        d.polygon([(x - x0, y - y0) for x, y in pts], fill=1)
    return np.asarray(im).astype(bool)


def disk(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1]
    return x * x + y * y <= r * r + r


def seeds(name, p, shape):
    x0, y0 = p["box"][:2]
    fg = np.zeros(shape, bool)
    path = os.path.join(HERE, "masks", name + ".png")
    if p.get("model", "birefnet-general-lite") != "none" and os.path.exists(path):
        m = np.asarray(Image.open(path)) > 110
        lab, n = ndi.label(m)
        if n:
            sizes = ndi.sum(m, lab, range(1, n + 1))
            big = [i + 1 for i, s in enumerate(sizes) if s >= max(sizes) * p.get("min_part", 0.05)]
            fg = ndi.binary_erosion(np.isin(lab, big), iterations=p.get("erode", 1))
    if p.get("fg"):
        fg |= poly_mask(shape, p["fg"], x0, y0)
    bg = np.zeros(shape, bool)
    open_ = p.get("open", "")
    if "t" not in open_:
        bg[0, :] = True
    if "b" not in open_:
        bg[-1, :] = True
    if "l" not in open_:
        bg[:, 0] = True
    if "r" not in open_:
        bg[:, -1] = True
    if p.get("reach"):
        bg |= ~ndi.binary_dilation(fg, structure=disk(p["reach"]))
    if p.get("keep"):
        bg |= ~poly_mask(shape, p["keep"], x0, y0)
    if p.get("bg"):
        bg |= poly_mask(shape, p["bg"], x0, y0)
    fg &= ~bg
    return fg, bg


def cut(name, ref):
    p = PIECES[name]
    x0, y0, x1, y1 = p["box"]
    crop = ref[y0:y1, x0:x1]
    fg, bg = seeds(name, p, crop.shape[:2])
    markers = np.zeros(crop.shape[:2], np.int32)
    markers[bg] = 1
    markers[fg] = 2
    elev = ndi.gaussian_filter(255.0 - crop.max(2), p.get("blur", 0.7))
    m = watershed(elev, markers) == 2
    if p.get("cut"):
        m &= ~poly_mask(m.shape, p["cut"], x0, y0)
    lab, n = ndi.label(m)
    if n > 1:                                        # drop specks not joined to the piece
        sizes = ndi.sum(m, lab, range(1, n + 1))
        m = np.isin(lab, [i + 1 for i, s in enumerate(sizes) if s >= p.get("speck", 30)])
    rgba = np.dstack([crop, (m * 255).astype(np.uint8)]).copy()
    for src, dst in p.get("patch", []):
        sx0, sy0, sx1, sy1 = src
        dx, dy = dst
        piece = ref[sy0:sy1, sx0:sx1]
        h, w = piece.shape[:2]
        rgba[dy - y0:dy - y0 + h, dx - x0:dx - x0 + w, :3] = piece
        rgba[dy - y0:dy - y0 + h, dx - x0:dx - x0 + w, 3] = 255
    ys, xs = np.nonzero(rgba[..., 3])
    if not len(xs):
        return None, None
    bx0, by0, bx1, by1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    img = Image.fromarray(rgba[by0:by1, bx0:bx1].astype(np.uint8), "RGBA")
    fx, fy = p["foot"]
    return img, {"foot": [int(fx - x0 - bx0), int(fy - y0 - by0)], "at": [int(x0 + bx0), int(y0 + by0)]}


def main(out, names):
    os.makedirs(out, exist_ok=True)
    ref = np.asarray(Image.open(REF).convert("RGB"))
    meta_path = os.path.join(out, "pieces.json")
    meta = json.load(open(meta_path)) if os.path.exists(meta_path) else {}
    for n in names:
        img, info = cut(n, ref)
        if img is None:
            print(n, "EMPTY")
            continue
        img.save(os.path.join(out, n + ".png"))
        meta[n] = info
    json.dump(meta, open(meta_path, "w"), indent=1, sort_keys=True)


if __name__ == "__main__":
    args = sys.argv[1:]
    out = os.path.join(ROOT, "build", "refkit")
    if args and ("/" in args[0] or args[0].startswith(".")):
        out = args.pop(0)
    main(out, args or list(PIECES))
