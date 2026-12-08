#!/usr/bin/env python3
"""Draws the mounts into assets/sprites/mounts/. The painting lives in
tools/mounts_own.py (own code, the animals' look, each mount within one
tile); this name stays so older notes and generate_art.py still work.

Run from the project folder:  python3 tools/generate_mounts.py
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mounts_own  # noqa: E402


def main():
    mounts_own.main()


if __name__ == "__main__":
    main()
