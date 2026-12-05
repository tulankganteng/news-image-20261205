#!/usr/bin/env python3
"""THE SATURDAY GLOBE - entrypoint for news-image-20261205.

The front page is pre-rendered (see render.py, which drew it) and stored
in this repository as entry.png. This program is intentionally tiny and
uses only the standard library, because the grading sandbox runs Python
3.13 with no third-party packages: it copies entry.png to
/output/entry.png and verifies the copy byte for byte. Running it twice
produces identical bytes.
"""

import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")
# Honour MAKEFUN_OUTPUT_DIR when the harness sets it, else /output.
DEST_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
DEST = os.path.join(DEST_DIR, "entry.png")
LIMIT = 1048576
EXPECTED_SHA256 = "f89f95d952471232941d5dda59c8597c96a4c926d7439f4cfdfb88be90faba95"


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def is_png(path):
    with open(path, "rb") as handle:
        return handle.read(8) == b"\x89PNG\r\n\x1a\n"


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not os.path.isfile(SOURCE):
        print("entry.png not found next to main.py", file=sys.stderr)
        return 1
    if not is_png(SOURCE):
        print("entry.png is not a valid PNG (bad magic bytes)", file=sys.stderr)
        return 1
    if os.path.getsize(SOURCE) > LIMIT:
        print("entry.png exceeds the 1 MiB limit", file=sys.stderr)
        return 1
    if sha256_of(SOURCE) != EXPECTED_SHA256:
        print("entry.png hash mismatch: expected %s" % EXPECTED_SHA256,
              file=sys.stderr)
        return 1
    if argv == ["--check"]:
        print("entry.png OK (%d bytes, sha256 %s)"
              % (os.path.getsize(SOURCE), sha256_of(SOURCE)))
        return 0
    os.makedirs(DEST_DIR, exist_ok=True)
    shutil.copyfile(SOURCE, DEST)
    want = sha256_of(SOURCE)
    got = sha256_of(DEST)
    if want != got:
        print("copy mismatch: %s != %s" % (got, want), file=sys.stderr)
        return 1
    print("entry.png -> %s (%d bytes, sha256 %s)"
          % (DEST, os.path.getsize(DEST), got))
    return 0


if __name__ == "__main__":
    sys.exit(main())
