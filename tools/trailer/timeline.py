"""The trailer's cut list: one clock shared by the score (score.py) and the
picture (edit.py), so every cut lands on the music.

Times are seconds from the first frame. From 7.2 s the music runs at
100 BPM: a beat is 0.6 s and a bar 2.4 s.
"""

FPS = 30
LENGTH = 46.0
BPM = 100
BEAT = 60.0 / BPM
BAR = BEAT * 4
GRID = 7.2  # where the ostinato's first bar starts

# Shots: (start, end, source, source_in, options)
#   source "vista" / "black" / "title" are drawn by edit.py; anything else
#   is a folder of frames recorded by render.sh. source_in is the second of
#   the recording the shot starts from.
SHOTS = [
    (0.00, 4.00, "black", 0, {}),
    (4.00, 7.20, "vista", 0, {"grade": "night"}),
    (7.20, 9.60, "sanctuary", 3.4, {"grade": "warm"}),
    (9.60, 12.00, "forest", 3.2, {"grade": "warm"}),
    (12.00, 14.40, "village", 3.4, {"grade": "dusk"}),
    (14.40, 16.80, "golden", 3.6, {"grade": "gold"}),
    (16.80, 18.60, "storm", 5.0, {"grade": "storm", "flash_in": 0.35}),
    (18.60, 21.00, "wolves", 4.6, {"grade": "night", "zoom": 1.04}),
    (21.00, 22.80, "goblins", 4.2, {"grade": "fire"}),
    (22.80, 24.00, "blizzard", 5.8, {"grade": "cold"}),
    (24.00, 27.60, "bloodmoon", 4.4, {"grade": "bloodnight"}),
    (27.60, 30.60, "black", 0, {}),
    (30.60, 32.70, "keeper", 3.2, {"grade": "blood", "flash_in": 0.25}),
    (32.70, 34.20, "ego", 3.55, {"grade": "blood"}),
    (34.20, 34.80, "montage", 0, {"grade": "blood", "montage": 0}),
    (34.80, 35.40, "montage", 0, {"grade": "fire", "montage": 1}),
    (35.40, 36.00, "montage", 0, {"grade": "night", "montage": 2}),
    (36.00, 36.60, "montage", 0, {"grade": "gold", "montage": 3}),
    (36.60, 38.10, "keeper", 6.3, {"grade": "blood", "flash_out": 0.3}),
    (38.10, 38.60, "black", 0, {}),
    (38.60, LENGTH, "title", 0, {}),
]

# Text: (start, end, text, style)
TEXT = [
    (1.20, 3.80, "Every land has a heart.", "card"),
    (7.50, 9.45, "Learn the land.", "act"),
    (12.25, 14.25, "Put down roots.", "act"),
    (16.95, 18.55, "Hold what you built.", "act"),
    (28.30, 30.45, "The heart notices you.", "card_red"),
]

# Sound cues the score places (seconds).
HEARTBEATS_OPEN = [0.25, 1.55, 2.85]
THUNDER = 16.80
BIG_HEARTBEAT = 28.20
BRAAM = 30.60
EGO = 32.70
MONTAGE_HITS = [34.20, 34.80, 35.40, 36.00]
FINAL_HIT = 38.10
TITLE_BEATS = [39.20, 40.40, 41.60, 42.80, 44.00]
TITLE_LINE = (41.00, "Reach the heart.")
SMALL_LINES = [(42.50, "14 races  ·  9 classes  ·  1200 levels  ·  an endless world"),
               (43.30, "Solo or together  ·  Windows  ·  Android")]
