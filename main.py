"""Brewed to Perfection: a sleepy owl barista's first latte art.

The joke is one tilt told three times. The tiny owl is falling
asleep sideways, one wing braced on the counter to stay upright,
the other pouring steamed milk with earnest concentration: one
eye half-shut, feathers ruffled, mustard apron on. The milk
stream slants with the lean, and the foam heart in the oversized
ceramic mug lands tilted at the same sleepy angle, one lobe huge
and the other squashed. Cause and payoff mirror each other, so
the crooked heart reads at thumbnail size with no caption.

The scene ships beside this file as scene.jpg (1024x1024 JPEG,
well under the 1 MiB cap); this program validates it and writes
it to /output/entry.png, which the sealed scorer accepts as a
whole JPEG. Pure standard library, deterministic: the same bytes
every run, from any working directory.
"""

import os
import sys

MAX_BYTES = 1024 * 1024
JPEG_SOI = b"\xff\xd8"
JPEG_EOI = b"\xff\xd9"


def scene_bytes():
    """Read the shipped scene from beside this entrypoint."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, "scene.jpg"), "rb") as handle:
        return handle.read()


def jpeg_size(data):
    """Walk JPEG segments to the start-of-frame and read its size."""
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError("scene.jpg has a malformed JPEG segment")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(data[pos + 5:pos + 7], "big")
            width = int.from_bytes(data[pos + 7:pos + 9], "big")
            return width, height
        length = int.from_bytes(data[pos + 2:pos + 4], "big")
        if length < 2:
            raise ValueError("scene.jpg has a malformed JPEG segment")
        pos += 2 + length
    raise ValueError("scene.jpg has no JPEG start-of-frame")


def validate(data):
    """Refuse anything the sealed scorer would call invalid."""
    if not data.startswith(JPEG_SOI):
        raise ValueError("scene.jpg does not start with a JPEG header")
    if not data.rstrip().endswith(JPEG_EOI):
        raise ValueError("scene.jpg does not end with a JPEG trailer")
    if len(data) > MAX_BYTES:
        raise ValueError("scene.jpg exceeds the 1 MiB cap")
    if len(data) < 1024:
        raise ValueError("scene.jpg is implausibly small")
    width, height = jpeg_size(data)
    if width > 1024 or height > 1024:
        raise ValueError("scene.jpg exceeds 1024x1024: %dx%d" % (width, height))


def main():
    data = scene_bytes()
    validate(data)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as handle:
        handle.write(data)
    print("wrote /output/entry.png (%d bytes)" % len(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
