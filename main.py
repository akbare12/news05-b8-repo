#!/usr/bin/env python3
"""Copy the pre-rendered news page into the grader output directory.

Standard library only: the image is rendered at build time by gen.py
(which uses Pillow) and committed as entry.png.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, destination)
    print("wrote", destination, os.path.getsize(destination), "bytes")


if __name__ == "__main__":
    main()
