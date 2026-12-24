"""Put the hand-drawn dusk forest art (assets/sprites/dusk/) into the game's shared sheets.

The dusk art is drawn by hand in Pixelorama, one object at a time; this script only
copies those finished pictures into the cells the game already reads:

  assets/tiles/terrain.png    Gloomwood (dark grass) row: the six dusk grass tiles
                              (plain variants 0-5, featured 6-11); Flagstones row:
                              the two dusk flagstone tiles.
  assets/sprites/flora_small.png  flowers 0-2, grass tufts 6-7, red caps 11,
                              pebbles 13, bones 17: the dusk flowers, tufts,
                              mushrooms, rock and skull, each standing on the
                              bottom of its 32x32 cell.

Run it again after tools/generate_flora.py or tools/generate_ground.py, which
redraw those sheets from scratch:

    python tools/dusk_install.py
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUSK = os.path.join(ROOT, 'assets', 'sprites', 'dusk')
TILE = 44
DARK_GRASS, FLAGSTONE = 5, 24
SMALL = 32


def art(name):
    return Image.open(os.path.join(DUSK, name + '.png')).convert('RGBA')


def install_terrain():
    path = os.path.join(ROOT, 'assets', 'tiles', 'terrain.png')
    sheet = Image.open(path).convert('RGBA')
    grass = [art('ground_grass_%d' % i) for i in range(1, 7)]
    for v in range(12):
        tile = grass[v % 3] if v < 6 else grass[3 + v % 3]
        sheet.paste(tile, (v * TILE, DARK_GRASS * TILE))
    flags = [art('ground_flag_1'), art('ground_flag_2')]
    for v in range(12):
        sheet.paste(flags[v % 2], (v * TILE, FLAGSTONE * TILE))
    sheet.save(path)


def install_small():
    path = os.path.join(ROOT, 'assets', 'sprites', 'flora_small.png')
    sheet = Image.open(path).convert('RGBA')
    cells = {0: 'flower_red', 1: 'flower_white', 2: 'flower_orange', 6: 'grass_a', 7: 'grass_b',
             11: 'mush_b', 13: 'rock_s', 17: 'skull'}
    for index, name in cells.items():
        pic = art(name)
        cell = Image.new('RGBA', (SMALL, SMALL), (0, 0, 0, 0))
        cell.alpha_composite(pic, ((SMALL - pic.width) // 2, SMALL - pic.height - 2))
        sheet.paste(cell, (index * SMALL, 0))
    sheet.save(path)


if __name__ == '__main__':
    install_terrain()
    install_small()
    print('dusk art installed')
