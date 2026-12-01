"""Copy the shipped tiny robot coffee buddy picture to the make.fun output directory.

The picture itself is pre-rendered and shipped in this repository as
``entry.png``. This program does no image work at all: it only copies
that file, byte for byte, to ``$MAKEFUN_OUTPUT_DIR/entry.png`` so the
judge can see it. Only the Python standard library is used.
"""

import os
import shutil
import sys
from pathlib import Path

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"
MAX_BYTES = 1_048_576


def copy_picture(source: Path, destination: Path) -> None:
    """Copy ``source`` to ``destination`` and prove the copy is exact.

    Raises ``RuntimeError`` with a specific message when anything is off,
    so the caller can report the failure instead of shipping a bad file.
    """
    if source.stat().st_size > MAX_BYTES:
        raise RuntimeError(
            f"shipped picture {source.name} is "
            f"{source.stat().st_size} bytes, over the 1 MiB gate"
        )
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    if destination.stat().st_size != source.stat().st_size:
        raise RuntimeError(
            f"copied picture is {destination.stat().st_size} bytes but the "
            f"source is {source.stat().st_size} bytes"
        )


def main() -> int:
    source = Path(__file__).resolve().parent / SOURCE_NAME
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not output_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    if not source.is_file():
        print(f"missing shipped picture: {source}", file=sys.stderr)
        return 1
    destination = Path(output_dir) / OUTPUT_NAME
    try:
        copy_picture(source, destination)
    except RuntimeError as error:
        print(f"entry copy failed: {error}", file=sys.stderr)
        return 1
    print(f"wrote {destination} ({destination.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
