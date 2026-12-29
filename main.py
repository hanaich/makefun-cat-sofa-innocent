#!/usr/bin/env python3
"""One Image: The Cat Who Definitely Didn't Touch the Sofa (v3).

The v3 image is a single gag, after v2's many-props version fell in the
blind rounds: one chubby orange tabby sits upright and regal INSIDE a
huge hollow torn open in a teal sofa, ringed by a halo of white
stuffing, front paws neatly together, huge innocent eyes staring into
the camera. No props, no text: cat enthroned in the wreckage, denying
everything, readable at thumbnail size.

Copies the bundled entry.png to /output/entry.png after validating that it
is a 1024x1024 PNG of at most 1 MiB, matching the competition gate.
Stdlib only. An optional argv[1] overrides the output path for local tests.
"""

import os
import struct
import sys

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576  # 1 MiB
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def validate_png(data: bytes) -> None:
    # v3: reject empty/truncated reads up front, before any header parsing.
    if len(data) < 33:  # signature + IHDR chunk is the smallest whole header
        raise ValueError(f"entry.png is only {len(data)} bytes, not a whole PNG")
    if len(data) > MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png is not a PNG file")
    # IHDR is the first chunk: 4-byte length, b"IHDR", then width/height.
    if data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")
    # A whole PNG ends with the IEND chunk; a truncated copy must not pass.
    if not data.endswith(b"IEND\xaeB`\x82"):
        raise ValueError("entry.png is truncated (no IEND trailer)")


def main(argv: list[str]) -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    destination = argv[1] if len(argv) > 1 else "/output/entry.png"

    with open(source, "rb") as fh:
        data = fh.read()
    validate_png(data)

    parent = os.path.dirname(os.path.abspath(destination))
    os.makedirs(parent, exist_ok=True)
    with open(destination, "wb") as fh:
        fh.write(data)

    # Read back and confirm the copy is byte-identical to the source image.
    with open(destination, "rb") as fh:
        written = fh.read()
    if written != data:
        raise ValueError("output entry.png does not match the bundled image")
    validate_png(written)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
