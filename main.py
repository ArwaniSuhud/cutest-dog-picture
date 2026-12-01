#!/usr/bin/env python3
"""Cutest Dog Picture Showdown — entry builder.

Copies the bundled ``dog.jpg`` byte-for-byte to
``$MAKEFUN_OUTPUT_DIR/entry.png`` and then self-verifies the
competition gate before exiting:

* output is a real JPEG (``FF D8`` magic)
* dimensions read from the JPEG SOF marker are at most 1024 x 1024
* file size is at most 1 MiB (1,048,576 bytes)

Python 3.13 standard library only. Deterministic, no network.
Exit code is 0 when every gate passes, 1 otherwise.
"""

from __future__ import annotations

import os
import sys

SOURCE_NAME = "dog.jpg"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024

JPEG_MAGIC = b"\xff\xd8"

# JPEG SOF markers that carry width/height (baseline + extended,
# progressive, lossless, differential — but not DHT/DAC/JPG).
SOF_MARKERS = frozenset(
    {
        0xC0, 0xC1, 0xC2, 0xC3,
        0xC5, 0xC6, 0xC7,
        0xC9, 0xCA, 0xCB,
        0xCD, 0xCE, 0xCF,
    }
)

# Markers with no length field after them.
STANDALONE_MARKERS = frozenset({0x01, 0xD8, 0xD9, *range(0xD0, 0xD8)})


def read_jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Return (width, height) parsed from the first SOF marker.

    Raises ValueError when no SOF marker is found or the stream is
    truncated or malformed.
    """
    if not data.startswith(JPEG_MAGIC):
        raise ValueError("not a JPEG: missing FF D8 magic")

    pos = 2
    end = len(data)
    while pos + 1 < end:
        if data[pos] != 0xFF:
            raise ValueError(f"expected marker prefix at offset {pos}")
        marker = data[pos + 1]
        # Skip padding 0xFF bytes and stuffed 0x00 bytes.
        while marker in (0xFF, 0x00):
            pos += 1
            if pos + 1 >= end:
                raise ValueError("truncated marker")
            marker = data[pos + 1]
        pos += 2

        if marker in STANDALONE_MARKERS:
            continue
        if pos + 2 > end:
            raise ValueError("truncated segment length")
        length = int.from_bytes(data[pos:pos + 2], "big")
        if length < 2 or pos + length > end:
            raise ValueError("segment length out of range")
        if marker in SOF_MARKERS:
            if length < 7:
                raise ValueError("SOF segment too short")
            height = int.from_bytes(data[pos + 3:pos + 5], "big")
            width = int.from_bytes(data[pos + 5:pos + 7], "big")
            return width, height
        pos += length

    raise ValueError("no SOF marker found")


def check_gate(path: str) -> list[str]:
    """Run every gate check on the written file; return failure lines."""
    problems: list[str] = []
    try:
        with open(path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        return [f"cannot read output: {exc}"]

    size = len(data)
    if size > MAX_BYTES:
        problems.append(
            f"size {size} bytes exceeds {MAX_BYTES} bytes"
        )

    if not data.startswith(JPEG_MAGIC):
        problems.append("missing JPEG magic FF D8")
    else:
        try:
            width, height = read_jpeg_dimensions(data)
        except ValueError as exc:
            problems.append(f"cannot parse dimensions: {exc}")
        else:
            if width > MAX_WIDTH or height > MAX_HEIGHT:
                problems.append(
                    f"dimensions {width}x{height} exceed "
                    f"{MAX_WIDTH}x{MAX_HEIGHT}"
                )
            else:
                print(f"dimensions: {width}x{height} px")

    print(f"size: {size} bytes")
    return problems


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, OUTPUT_NAME)

    try:
        with open(source, "rb") as src:
            payload = src.read()
    except OSError as exc:
        print(f"FAIL: cannot read {source}: {exc}", file=sys.stderr)
        return 1

    if not payload:
        print(f"FAIL: {source} is empty", file=sys.stderr)
        return 1

    try:
        with open(target, "wb") as dst:
            dst.write(payload)
    except OSError as exc:
        print(f"FAIL: cannot write {target}: {exc}", file=sys.stderr)
        return 1

    # Byte-for-byte guarantee: the copy must be exactly the source.
    if os.path.getsize(target) != len(payload):
        print(
            f"FAIL: {target} size mismatch after copy",
            file=sys.stderr,
        )
        return 1

    print(f"copied {SOURCE_NAME} -> {target} ({len(payload)} bytes)")

    problems = check_gate(target)
    if problems:
        for line in problems:
            print(f"FAIL: {line}", file=sys.stderr)
        return 1

    print("GATE: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
