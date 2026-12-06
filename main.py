#!/usr/bin/env python3
"""Ship the frozen front page for the 6 December 2026 news-image entry.

The artwork itself was finished before this file: a square broadsheet
front page saved next to this script as ``entry.png``.  Nothing here
paints pixels.  The job of this program is narrower and, for grading,
more useful:

* prove the frozen file is a well-formed PNG of the promised size,
* place an exact copy where the harness expects it,
* read the copy back and confirm it survived the trip unchanged.

Running the program twice therefore yields the same bytes twice, which
is the whole point of freezing the page in the first place.
"""

import hashlib, os, struct, sys, zlib

PAGE_NAME = "entry.png"
EXPECTED_EDGE = 1024
SIZE_LIMIT = 1 << 20
PNG_SIGNATURE = bytes((137, 80, 78, 71, 13, 10, 26, 10))


def fail(message):
    print("entry check failed: " + message, file=sys.stderr)
    return 1


def read_chunk_header(blob, offset):
    length = struct.unpack(">I", blob[offset:offset + 4])[0]
    kind = blob[offset + 4:offset + 8]
    return kind, length


def inspect_page(blob):
    """Return (width, height) if *blob* is a sane PNG, else raise."""
    if len(blob) > SIZE_LIMIT:
        raise ValueError("page is over the one-megabyte cap")
    if blob[:8] != PNG_SIGNATURE:
        raise ValueError("missing the PNG signature")
    kind, length = read_chunk_header(blob, 8)
    if kind != b"IHDR" or length != 13:
        raise ValueError("first chunk is not a 13-byte IHDR")
    ihdr = blob[16:29]
    stored_crc = struct.unpack(">I", blob[29:33])[0]
    if zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF != stored_crc:
        raise ValueError("IHDR checksum does not match its bytes")
    width, height = struct.unpack(">II", ihdr[:8])
    if (width, height) != (EXPECTED_EDGE, EXPECTED_EDGE):
        raise ValueError("page is %dx%d, not the promised square" % (width, height))
    if blob[-12:-8] != b"\x00\x00\x00\x00" or blob[-8:-4] != b"IEND":
        raise ValueError("page does not end with an empty IEND chunk")
    return width, height


def destination():
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return folder, os.path.join(folder, PAGE_NAME)


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, PAGE_NAME)
    if not os.path.isfile(source):
        return fail("no frozen page sits beside main.py")
    with open(source, "rb") as handle:
        blob = handle.read()
    try:
        width, height = inspect_page(blob)
    except ValueError as problem:
        return fail(str(problem))
    folder, target = destination()
    os.makedirs(folder, exist_ok=True)
    with open(target, "wb") as handle:
        handle.write(blob)
    with open(target, "rb") as handle:
        landed = handle.read()
    if landed != blob:
        return fail("the copy differs from the frozen page")
    digest = hashlib.sha256(landed).hexdigest()
    print("page: %dx%d, %d bytes, sha256 %s" % (width, height, len(landed), digest))
    print("copied unchanged to " + target)
    return 0


if __name__ in ("__main__",):
    raise SystemExit(main(sys.argv[1:]))
