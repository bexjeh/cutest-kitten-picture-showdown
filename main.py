"""Cutest Kitten Picture Showdown entry, revision 3.

Writes the entry picture (kitten.jpg, a 1024x1024 JPEG of a tiny grey
tabby kitten fast asleep on a laptop keyboard, its head resting on the
keys, one small paw draped over the spacebar, warm screen glow on its
face) to entry.png in the output directory, byte for byte. Before
reporting success the program verifies the written file itself: it must
be a whole JPEG no larger than 1 MiB whose frame header reads
1024x1024 pixels.

Revision 3 takes a new scene: v1 was an orange tabby peeking from a
knitted basket and r2 a grey tabby in a rain puddle under an umbrella,
and r2 scored well below v1 — the rain and umbrella cluttered the cute
factor instead of framing the kitten's face. R3 makes the sleeping face
the hero and the keyboard the joke. Freshness checked against all 2,576
field titles: "keyboard" scores 0 hits; the first butterfly concept was
rejected before use because "butterfly" scores 158 hits, including one
entry with a cross-eyed kitten at a butterfly on its nose.

The output directory is $MAKEFUN_OUTPUT_DIR when the harness sets it,
otherwise /output when that directory exists (the path the bounty rules
name), otherwise the current directory. The write is deterministic: the
same shipped file always produces the same output bytes. The program
reads nothing from the network and writes nothing outside the output
directory.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "kitten.jpg")
# r3 picture: grey tabby kitten asleep on a laptop keyboard, paw on the
# spacebar — a fresh scene the field has not used, with the sleeping
# face as the hero.
JPEG_MAX_BYTES = 1048576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024


def pick_output_dir():
    env_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_dir:
        return env_dir
    if os.path.isdir("/output"):
        return "/output"
    return "."


def file_sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while True:
            chunk = handle.read(65536)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def jpeg_dimensions(path):
    """Return the (width, height) of a JPEG file, or None if it is not a
    whole JPEG with a readable frame header. A whole JPEG starts with the
    SOI marker (FF D8) and ends with the EOI marker (FF D9); the frame
    header (SOF0 or SOF2 segment) carries the pixel dimensions."""
    with open(path, "rb") as handle:
        data = handle.read()
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        return None
    if data[-2] != 0xFF or data[-1] != 0xD9:
        return None
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            return None
        marker = data[pos + 1]
        if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
            pos += 2
            continue
        seg_len = (data[pos + 2] << 8) | data[pos + 3]
        if seg_len < 2 or pos + 2 + seg_len > len(data):
            return None
        if marker in (0xC0, 0xC2):
            if seg_len < 7:
                return None
            height = (data[pos + 5] << 8) | data[pos + 6]
            width = (data[pos + 7] << 8) | data[pos + 8]
            return (width, height)
        pos += 2 + seg_len
    return None


def main():
    if not os.path.isfile(SOURCE):
        print("error: entry picture kitten.jpg is missing", file=sys.stderr)
        return 1
    out_dir = pick_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(SOURCE, target)
    if file_sha256(SOURCE) != file_sha256(target):
        print("error: output does not match the entry picture", file=sys.stderr)
        return 1
    size = os.path.getsize(target)
    if size > JPEG_MAX_BYTES:
        print("error: output exceeds the 1 MiB limit (%d bytes)" % size,
              file=sys.stderr)
        return 1
    dims = jpeg_dimensions(target)
    if dims is None:
        print("error: output is not a complete JPEG", file=sys.stderr)
        return 1
    if dims != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        print("error: output is %dx%d, expected %dx%d" % (
            dims[0], dims[1], EXPECTED_WIDTH, EXPECTED_HEIGHT),
            file=sys.stderr)
        return 1
    print("wrote %s (%d bytes)" % (target, os.path.getsize(target)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
