#!/usr/bin/env python3
"""Entrypoint for the Monday 7 December 2026 news-image entry.

Copies the pre-rendered front page (entry.png, sitting next to this file)
into the output directory named by MAKEFUN_OUTPUT_DIR (default /output),
creating that directory when it does not exist yet.

The PNG's own header is read to check its size: a warning goes to standard
error when the file is bigger than 1 MiB, is not a PNG at all, or is larger
than 1024 by 1024 pixels. The copy still happens in those cases; the
warning is the signal, not a failure.

Exit codes: 0 on a successful copy, 1 when entry.png is missing.

Standard library only — nothing here needs installing.
"""

import os
import shutil
import struct
import sys

MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def png_dimensions(path):
    """Read width and height from a PNG header, or return None."""
    try:
        with open(path, "rb") as handle:
            head = handle.read(33)
    except OSError:
        return None
    if len(head) < 33 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        sys.stderr.write("error: entry.png not found next to main.py\n")
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)
    if os.path.getsize(target) != os.path.getsize(source):
        sys.stderr.write("warning: copied file size does not match entry.png\n")

    size = os.path.getsize(source)
    dims = png_dimensions(source)
    if size > MAX_BYTES:
        sys.stderr.write(
            "warning: entry.png is %d bytes, over the 1,048,576 byte limit\n" % size
        )
    if dims is None:
        sys.stderr.write("warning: entry.png does not look like a PNG file\n")
    else:
        width, height = dims
        if width > MAX_SIDE or height > MAX_SIDE:
            sys.stderr.write(
                "warning: entry.png is %dx%d, over the 1024x1024 limit\n"
                % (width, height)
            )

    print("copied entry.png to %s" % target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
