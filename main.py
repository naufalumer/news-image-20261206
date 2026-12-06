#!/usr/bin/env python3
"""Publish the finished front page.

This entrypoint does one small job: it takes the rendered newspaper
image, ``entry.png``, sitting next to this file, checks that it is a
genuine PNG inside the competition's limits, and places a copy in the
output directory where the grader expects it.

The output directory comes from ``MAKEFUN_OUTPUT_DIR`` when that
variable is set, and falls back to ``/output`` otherwise. Only the
standard library is used, so the script runs on a bare Python 3.13.

Usage:  python3 main.py
"""

import os
import shutil
import struct
import sys
from pathlib import Path

# The eight bytes every PNG file starts with.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# Competition limits for the delivered image.
MAX_FILE_BYTES = 1_048_576          # 1 MiB
MAX_SIDE_PIXELS = 1024              # square, at most 1024 x 1024

SOURCE_NAME = "entry.png"
TARGET_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"


def die(message):
    """Print an error and stop with a non-zero exit code."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_dimensions(data):
    """Return the (width, height) stored in a PNG's IHDR chunk.

    The IHDR chunk always comes first, right after the 8-byte
    signature: 4 bytes of length, 4 bytes spelling "IHDR", then 13
    bytes of header data whose first eight bytes are the width and
    height as big-endian unsigned integers.
    """
    if len(data) < 33:
        die("entry.png is too short to hold a PNG header")
    chunk_length = struct.unpack(">I", data[8:12])[0]
    if chunk_length != 13:
        die(f"IHDR chunk should be 13 bytes, found {chunk_length}")
    chunk_type = data[8 + 4:8 + 8]
    if chunk_type != b"IHDR":
        die("entry.png has no IHDR chunk where one should be")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def check_image(path):
    """Validate the rendered image and return its dimensions."""
    if not path.is_file():
        die(f"no image found at {path}")
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        die(f"entry.png is {size} bytes, over the 1 MiB limit")
    data = path.read_bytes()
    if data[:8] != PNG_SIGNATURE:
        die("entry.png does not start with the PNG signature")
    width, height = read_dimensions(data)
    if width > MAX_SIDE_PIXELS or height > MAX_SIDE_PIXELS:
        die(f"entry.png is {width}x{height}, over the 1024x1024 limit")
    if width == 0 or height == 0:
        die("entry.png reports a zero width or height")
    return width, height


def main():
    here = Path(__file__).resolve().parent
    source = here / SOURCE_NAME
    width, height = check_image(source)

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / TARGET_NAME
    shutil.copyfile(source, target)

    print(f"published {width}x{height} entry.png "
          f"({source.stat().st_size} bytes) to {target}")


if __name__ == "__main__":
    main()
