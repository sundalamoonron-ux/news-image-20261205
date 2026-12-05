#!/usr/bin/env python3
"""news-image-20261205 -- one-page newspaper of Saturday 5 December 2026.

The graded program: copy the shipped entry.png to the output directory.
The image itself is rendered at build time by render.py (Pillow + DejaVu
fonts, run on the builder's machine) and committed to this repository --
the "simplest entry" pattern the kit's RULES.txt documents ("a repository
holding the image and a one-line program that copies it there"). Copying
makes both grading runs byte-identical by construction.

Standard library only; no network, no randomness, no clock.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"),
                    os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
