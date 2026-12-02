"""Cutest Kitten Picture Showdown entry.

Writes the entry picture (kitten.jpg, a 1024x1024 JPEG of a tiny orange
tabby kitten peeking out of a knitted basket, paws on the rim, huge amber
eyes on the camera in warm golden light) to entry.png in the output
directory, byte for byte.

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
    print("wrote %s (%d bytes)" % (target, os.path.getsize(target)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
