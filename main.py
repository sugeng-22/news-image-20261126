#!/usr/bin/env python3
"""Place the bundled infographic at /output/entry.png.

generate.py is the program that drew the picture; this file only
delivers it. Standard library only, no network, deterministic.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PNG = os.path.join(HERE, "entry.png")
DEST = "/output/entry.png"


def deliver():
    folder = os.path.dirname(DEST)
    if folder:
        os.makedirs(folder, exist_ok=True)
    shutil.copyfile(PNG, DEST)


if __name__ == "__main__":
    deliver()
