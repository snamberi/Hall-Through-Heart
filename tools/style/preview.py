#!/usr/bin/env python3
"""Previews for judging art the way it is seen in play (docs/STYLE_GUIDE.md).

    context SHEET --frame WxH [--at COL,ROW] [--ground ROW] OUT.png
        The frame standing on a patch of ground, beside the player and a
        crate, at 1x and 3x, nearest-neighbour. Judge size, palette and
        contrast here, never on an empty background.
    tiles ROW OUT.png
        A 6x4 patch of terrain row ROW with its variants scattered, at 2x:
        look for seams and stamps that repeat.
    compare PATH OUT.png [--frame WxH] [--count N]
        The committed version (git HEAD) over the working copy, first N
        frames, at 2x.
    frames SHEET --frame WxH [--row R] OUT.png
        One row of a sheet (an animation) at 3x.
"""
import argparse
import io
import os
import random
import subprocess

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
TERRAIN = os.path.join(ROOT, "assets", "tiles", "terrain.png")
PLAYER = os.path.join(ROOT, "assets", "sprites", "player_sheet.png")
DECOR = os.path.join(ROOT, "assets", "sprites", "decor.png")
CRATE = 6          # Prop.Decor.CRATE
T = 44


def wh(s):
    w, h = (int(v) for v in s.lower().split("x"))
    return w, h


def ground_patch(w, h, row):
    sheet = Image.open(TERRAIN).convert("RGBA")
    out = Image.new("RGBA", (w, h))
    r = random.Random(5)
    for y in range(0, h, T):
        for x in range(0, w, T):
            v = r.randrange(12)
            out.paste(sheet.crop((v * T, row * T, v * T + T, row * T + T)), (x, y))
    return out


def context(args):
    fw, fh = wh(args.frame)
    col, row = (int(v) for v in args.at.split(","))
    sprite = Image.open(args.sheet).convert("RGBA").crop((col * fw, row * fh, col * fw + fw, row * fh + fh))
    player = Image.open(PLAYER).convert("RGBA").crop((0, 0, 96, 96))
    crate = Image.open(DECOR).convert("RGBA").crop((CRATE * 64, 0, CRATE * 64 + 64, 64))
    w = fw + 96 + 64 + 48
    h = max(fh, 96) + 24
    scene = ground_patch(w, h, args.ground)
    base = h - 12
    scene.alpha_composite(sprite, (8, base - fh + (fh - _foot(sprite))))
    scene.alpha_composite(player, (fw + 16, base - 96 + (96 - _foot(player))))
    scene.alpha_composite(crate, (fw + 96 + 24, base - 64 + (64 - _foot(crate))))
    big = scene.resize((w * 3, h * 3), Image.NEAREST)
    out = Image.new("RGBA", (w + 8 + big.width, big.height), (20, 18, 24, 255))
    out.paste(scene, (0, 0))
    out.paste(big, (w + 8, 0))
    out.save(args.out)


def _foot(img):
    box = img.getbbox()
    return box[3] if box else img.height


def tiles(args):
    patch = ground_patch(6 * T, 4 * T, args.row)
    patch.resize((patch.width * 2, patch.height * 2), Image.NEAREST).save(args.out)


def compare(args):
    rel = os.path.relpath(os.path.abspath(args.path), os.path.abspath(ROOT))
    old = Image.open(io.BytesIO(subprocess.run(["git", "-C", ROOT, "show", "HEAD:" + rel], capture_output=True, check=True).stdout)).convert("RGBA")
    new = Image.open(args.path).convert("RGBA")
    fw, fh = wh(args.frame) if args.frame else (min(old.width, 512), min(old.height, 256))
    cols = max(1, min(args.count, old.width // fw))
    out = Image.new("RGBA", (cols * fw, 2 * fh + 4), (70, 90, 60, 255))
    for k in range(cols):
        out.alpha_composite(old.crop((k * fw, 0, k * fw + fw, fh)), (k * fw, 0))
        out.alpha_composite(new.crop((k * fw, 0, k * fw + fw, fh)), (k * fw, fh + 4))
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(args.out)


def frames(args):
    fw, fh = wh(args.frame)
    sheet = Image.open(args.sheet).convert("RGBA")
    row = sheet.crop((0, args.row * fh, sheet.width, args.row * fh + fh))
    bg = Image.new("RGBA", row.size, (70, 90, 60, 255))
    bg.alpha_composite(row)
    bg.resize((bg.width * 3, bg.height * 3), Image.NEAREST).save(args.out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("context")
    c.add_argument("sheet"); c.add_argument("out"); c.add_argument("--frame", required=True)
    c.add_argument("--at", default="0,0"); c.add_argument("--ground", type=int, default=4)
    t = sub.add_parser("tiles")
    t.add_argument("row", type=int); t.add_argument("out")
    m = sub.add_parser("compare")
    m.add_argument("path"); m.add_argument("out"); m.add_argument("--frame"); m.add_argument("--count", type=int, default=6)
    f = sub.add_parser("frames")
    f.add_argument("sheet"); f.add_argument("out"); f.add_argument("--frame", required=True); f.add_argument("--row", type=int, default=0)
    args = ap.parse_args()
    {"context": context, "tiles": tiles, "compare": compare, "frames": frames}[args.cmd](args)


if __name__ == "__main__":
    main()
