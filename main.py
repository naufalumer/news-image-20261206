#!/usr/bin/env python3
"""news-image-20261206 entrypoint (Python 3.13, standard library only).

The entry is the poster beside this file: entry.png, a 1024x1024
newspaper front page summing up Sunday 6 December 2026's world news,
rendered from news.json by render.py. This program copies it to
/output/entry.png, then checks the gate's limits on it (whole PNG,
at most 1 MiB, at most 1024x1024) and reports them, so a bad image
fails loudly here instead of silently at the gate.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
/output:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def picture_size(path):
    """(width, height) from a PNG's IHDR, or None when it is no PNG."""
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 29 or head[:8] != PNG_MAGIC or head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)

    problems = []
    size = os.path.getsize(dst)
    if size > MAX_BYTES:
        problems.append(f"entry.png is {size} bytes (max {MAX_BYTES})")
    dims = picture_size(dst)
    if dims is None:
        problems.append("entry.png is not a PNG (bad magic or IHDR)")
    else:
        width, height = dims
        if width > MAX_WIDTH or height > MAX_HEIGHT:
            problems.append(
                f"entry.png is {width}x{height} pixels "
                f"(max {MAX_WIDTH}x{MAX_HEIGHT})"
            )
        if width < 1 or height < 1:
            problems.append(f"entry.png is {width}x{height} pixels (min 1x1)")
    if problems:
        for problem in problems:
            print(f"main.py: gate refuses entry.png: {problem}", file=sys.stderr)
        sys.exit(1)
    print(
        f"main.py: wrote {dst} ({size} bytes, "
        f"{dims[0]}x{dims[1]} pixels) — within the gate"
    )


if __name__ == "__main__":
    main()
