#!/usr/bin/env python3
"""Cutest Dog Picture Showdown - entry generator.

Copies the bundled dog.jpg byte-for-byte to the output directory as
entry.png (JPEG bytes are accepted by the gate; the file name is fixed
by the output contract). Python 3.13 stdlib only, deterministic, no
network, no randomness. Self-verifies the output gate before exiting.

Image: a tiny golden retriever puppy sitting in a woven basket,
soft warm light, clear cute subject, no caption or overlay.
"""

import hashlib
import os
import struct
import sys

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dog.jpg")
MAX_BYTES = 1_048_576
MAX_SIDE = 1024


def jpeg_dimensions(data: bytes):
    """Return (width, height) parsed from the JPEG SOF marker."""
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        i += 2 + length
    raise ValueError("no SOF marker found")


def main() -> int:
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")

    with open(SRC, "rb") as f:
        data = f.read()

    with open(out_path, "wb") as f:
        f.write(data)

    # Self-verify the output gate.
    ok_magic = data[:2] == b"\xff\xd8"
    width, height = jpeg_dimensions(data)
    ok_dims = width <= MAX_SIDE and height <= MAX_SIDE
    ok_size = len(data) <= MAX_BYTES
    sha = hashlib.sha256(data).hexdigest()

    print(f"entry: {out_path}")
    print(f"bytes: {len(data)} (max {MAX_BYTES})")
    print(f"dimensions: {width}x{height} (max {MAX_SIDE}x{MAX_SIDE})")
    print(f"sha256: {sha}")
    print(f"gate: magic={'PASS' if ok_magic else 'FAIL'} "
          f"dims={'PASS' if ok_dims else 'FAIL'} "
          f"size={'PASS' if ok_size else 'FAIL'}")

    if not (ok_magic and ok_dims and ok_size):
        print("GATE FAILED", file=sys.stderr)
        return 1
    print("GATE PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
