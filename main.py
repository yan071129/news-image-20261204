"""make.fun entry: one image summing up 4 December 2026's world news.

The program is Python 3.13, standard library only. It takes the image
stored beside it (entry.png) and writes it to /output/entry.png, or to
$MAKEFUN_OUTPUT_DIR/entry.png when that variable is set (handy for a
local run: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py).

The gate accepts a whole PNG or JPEG of at most 1 MiB and at most
1024 by 1024 pixels, and the judge sees exactly the bytes written.
Before copying, the program measures the picture and prints a warning
to stderr for every limit it is past, so a local run surfaces a
problem before submission. It copies the file either way.
"""

import os
import shutil
import struct
import sys

BYTE_LIMIT = 1048576
SIDE_LIMIT = 1024


def read_header(path):
    """Return (width, height) from a PNG IHDR or a JPEG frame header."""
    with open(path, "rb") as handle:
        head = handle.read(1 << 20)
    if len(head) >= 24 and head[:8] == b"\x89PNG\r\n\x1a\n":
        if head[12:16] == b"IHDR":
            width, height = struct.unpack(">II", head[16:24])
            return width, height
    if len(head) >= 3 and head[:3] == b"\xff\xd8\xff":
        pos = 2
        while pos + 9 <= len(head) and head[pos] == 0xFF:
            marker = head[pos + 1]
            if marker == 0xFF:
                pos += 1
            elif marker == 0x01 or 0xD0 <= marker <= 0xD8:
                pos += 2
            elif 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
                height = (head[pos + 5] << 8) | head[pos + 6]
                width = (head[pos + 7] << 8) | head[pos + 8]
                return width, height
            elif marker in (0xD9, 0xDA):
                return None
            else:
                pos += 2 + ((head[pos + 2] << 8) | head[pos + 3])
    return None


def check_limits(path):
    """List the gate limits the picture breaks, one line each."""
    problems = []
    size = os.path.getsize(path)
    if size > BYTE_LIMIT:
        problems.append(
            "size: entry.png is {:,} bytes, over the {:,} cap".format(
                size, BYTE_LIMIT
            )
        )
    dims = read_header(path)
    if dims is None:
        problems.append("format: could not read the picture dimensions")
    else:
        width, height = dims
        if width > SIDE_LIMIT or height > SIDE_LIMIT:
            problems.append(
                "dimensions: {}x{} pixels, over the {}x{} cap".format(
                    width, height, SIDE_LIMIT, SIDE_LIMIT
                )
            )
    return problems


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = os.path.join(out_dir, "entry.png")
    for problem in check_limits(source):
        print("warning: " + problem, file=sys.stderr)
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(source, target)
    print("wrote " + target)


if __name__ == "__main__":
    main()
