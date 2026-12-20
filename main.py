#!/usr/bin/env python3
"""World's Worst Guard Dog: The Snack Heist.

Writes the entry picture to /output/entry.png: a wordless comedy
cartoon of an overly friendly guard dog, cap on backwards, proudly
pouring a whole cookie jar into a tiny raccoon burglar's sack on
the kitchen counter while the raccoon gives a stuffed-cheek
thumbs-up. No words anywhere; the faces carry the joke.

The picture ships beside this file as guard_dog.png (1024x1024,
palette-quantised so it stays well under the 1 MiB gate). This
program validates the PNG signature and size, then writes fresh
bytes into the output directory so the result is world-readable
even though the repository itself is mounted read-only.
"""

import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "guard_dog.png")
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def load_picture(path):
    with open(path, "rb") as handle:
        data = handle.read()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("guard_dog.png is not a PNG file")
    if len(data) > MAX_BYTES:
        raise ValueError(f"picture is {len(data)} bytes, over the 1 MiB gate")
    # IHDR is the first chunk: width and height are big-endian uint32
    # at byte offsets 16 and 20.
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError(f"picture is {width}x{height}, over 1024x1024")
    return data, width, height


def main():
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    data, width, height = load_picture(SOURCE)
    os.makedirs(output_dir, exist_ok=True)
    destination = os.path.join(output_dir, "entry.png")
    with open(destination, "wb") as handle:
        handle.write(data)
    os.chmod(destination, 0o644)
    print(f"wrote {destination}: {width}x{height}, {len(data)} bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
