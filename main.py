"""Tiny Robot Coffee Buddy — art-jam entry copier.

The artwork ships pre-rendered as ``entry.png`` next to this script.
Running this module copies that file, unchanged, into the directory
named by the ``MAKEFUN_OUTPUT_DIR`` environment variable, under the
same filename. Only the Python standard library is used.
"""

import os
import shutil
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
MAX_FILE_SIZE = 1024 * 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def script_folder():
    """Return the directory holding this script and its artwork."""
    return os.path.dirname(os.path.abspath(__file__))


def validate_image(path):
    """Check that *path* is a readable PNG within the size limit.

    Returns the file size in bytes when the checks pass, otherwise
    raises a ``ValueError`` describing the first problem found.
    """
    size = os.path.getsize(path)
    if size <= 0:
        raise ValueError("artwork file is empty: %s" % path)
    if size > MAX_FILE_SIZE:
        raise ValueError(
            "artwork is %d bytes, over the %d byte limit" % (size, MAX_FILE_SIZE)
        )
    with open(path, "rb") as handle:
        header = handle.read(len(PNG_SIGNATURE))
        if header != PNG_SIGNATURE:
            raise ValueError("artwork is not a PNG file: %s" % path)
        chunk = handle.read(25)
    if len(chunk) < 25 or chunk[4:8] != b"IHDR":
        raise ValueError("artwork has no PNG header chunk: %s" % path)
    width = int.from_bytes(chunk[8:12], "big")
    height = int.from_bytes(chunk[12:16], "big")
    if width > 1024 or height > 1024:
        raise ValueError(
            "artwork is %dx%d, over the 1024x1024 limit" % (width, height)
        )
    return size


DEFAULT_OUTPUT_DIRNAME = "output"


def resolve_output_dir():
    """Pick the destination folder from the environment.

    Falls back to an ``output`` folder beside this script when the
    environment variable is missing, so a local run still works.
    """
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "")
    if not target:
        print(
            "MAKEFUN_OUTPUT_DIR unset; using ./%s instead" % DEFAULT_OUTPUT_DIRNAME
        )
        return os.path.join(script_folder(), DEFAULT_OUTPUT_DIRNAME)
    return target


def main():
    """Copy the artwork into the output directory and report success."""
    source = os.path.join(script_folder(), SOURCE_NAME)
    if not os.path.isfile(source):
        print("missing artwork: %s" % source, file=sys.stderr)
        return 1
    try:
        validate_image(source)
    except (OSError, ValueError) as problem:
        print("artwork failed validation: %s" % problem, file=sys.stderr)
        return 1
    destination_dir = resolve_output_dir()
    os.makedirs(destination_dir, exist_ok=True)
    destination = os.path.join(destination_dir, OUTPUT_NAME)
    shutil.copyfile(source, destination)
    print("wrote %s" % destination)
    return 0


if __name__ == "__main__":
    sys.exit(main())
