#!/usr/bin/env python3
"""news-image-20261205 v3 -- one-page newspaper of Saturday 5 December 2026.

The graded program: copy the shipped entry.png to the output directory.

The image itself is rendered at build time by render_v3.py (Pillow +
DejaVu Serif/Sans, run on the builder's machine) and committed to this
repository -- the "simplest entry" pattern the kit's RULES.txt documents
("a repository holding the image and a one-line program that copies it
there"). Copying makes both grading runs byte-identical by construction.

Page: THE SATURDAY FILE -- 33 dated, sourced stories from Saturday
5 December 2026, all first reported that day: Bitcoin's crash to
$41,399 (with a drawn price chart), Russia's overnight barrage on
Ukraine, the Fort Hood execution, Gambia votes, the Reko Diq siege,
Ebola past 12,500 cases, plus a world map with 12 numbered pins, a
UTC timeline and a date-check footer naming what was left out because
it belongs to Friday 4 Dec (Bolton sentence, F-16 crash, US jobs
report). Original editorial vector art, no photographs.

Standard library only; no network, no randomness, no clock.

Run:  MAKEFUN_OUTPUT_DIR=out python3 main.py   (writes out/entry.png)
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not outdir:
        outdir = "/output" if os.path.isdir("/output") else "out"
    os.makedirs(outdir, exist_ok=True)
    src = os.path.join(HERE, "entry.png")
    with open(src, "rb") as fh:
        head = fh.read(len(PNG_MAGIC))
    if head != PNG_MAGIC:
        raise SystemExit("entry.png is not a PNG file")
    size = os.path.getsize(src)
    if size > 1048576:
        raise SystemExit("entry.png exceeds the 1 MiB limit")
    shutil.copyfile(src, os.path.join(outdir, "entry.png"))


if __name__ == "__main__":
    main()
