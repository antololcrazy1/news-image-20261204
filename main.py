"""Entry program for the 4 December 2026 world-news picture.

The poster itself ships beside this file as entry.png. Running this
program checks that picture against the contest gate limits and then
places a fresh copy where the grader looks for it. Only the Python
standard library is used, so the run needs no network and no installs.
"""

import os
import struct
import sys

POSTER_NAME = "entry.png"
BYTE_LIMIT = 1048576
SIDE_LIMIT = 1024
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def poster_bytes():
    """Return the raw bytes of the poster stored next to this program."""
    here = os.path.dirname(os.path.abspath(__file__))
    with open(os.path.join(here, POSTER_NAME), "rb") as handle:
        return handle.read()


def png_dimensions(raw):
    """Read width and height from a PNG header, or fail loudly."""
    if len(raw) < 24 or not raw.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with a PNG signature")
    if raw[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", raw[16:24])
    return width, height


def check_gate(raw):
    """Refuse a poster that the picture gate would turn away."""
    if len(raw) > BYTE_LIMIT:
        raise ValueError(
            "entry.png holds %d bytes, past the %d byte cap" % (len(raw), BYTE_LIMIT)
        )
    width, height = png_dimensions(raw)
    if width < 1 or height < 1:
        raise ValueError("entry.png reports an empty canvas")
    if width > SIDE_LIMIT or height > SIDE_LIMIT:
        raise ValueError(
            "entry.png measures %dx%d, past the %dx%d cap"
            % (width, height, SIDE_LIMIT, SIDE_LIMIT)
        )
    return width, height


def publish(raw):
    """Write the poster bytes into the output folder as a new file."""
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, POSTER_NAME)
    with open(target, "wb") as handle:
        handle.write(raw)
    return target


def run():
    raw = poster_bytes()
    width, height = check_gate(raw)
    target = publish(raw)
    print("published %s (%dx%d, %d bytes)" % (target, width, height, len(raw)))
    return 0


if __name__ == "__main__":
    sys.exit(run())
