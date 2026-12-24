#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-only
"""Fails if a committed file is not plain text of a known kind, or lacks the licence line.

Usage: scripts/check_files.py

Models, built programs and archives are kept out by listing what may go in.
"""

import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

KINDS = {".md", ".py", ".svg", ".toml", ".yml"}
NAMES = {".gitignore", "CLA-SIGNED.txt"}
# Legal texts written by others, so they do not carry our licence line.
LEGAL_TEXTS = {"LICENSE", "CLA.md"}
LICENCE_LINE = re.compile(r"SPDX-License-Identifier: LGPL-2\.1-only( -->)?$")


def problem(path, mode, data):
    """What is wrong with one committed file, or None."""
    if mode not in ("100644", "100755"):
        return "is not a plain file"
    if path not in NAMES | LEGAL_TEXTS and PurePosixPath(path).suffix not in KINDS:
        return "is not of a kind on the allow list in scripts/check_files.py"
    try:
        text = data.decode()
    except UnicodeDecodeError:
        return "is not plain text"
    if "\0" in text:
        return "is not plain text"
    if path not in LEGAL_TEXTS and not any(LICENCE_LINE.search(line) for line in text.splitlines()[:5]):
        return "has no licence line (SPDX) in its first five lines"
    return None


def main():
    root = Path(__file__).resolve().parent.parent
    listing = subprocess.run(["git", "ls-files", "--stage", "-z"], cwd=root, capture_output=True, check=True).stdout
    bad = 0
    for entry in listing.decode().split("\0")[:-1]:
        info, path = entry.split("\t", 1)
        mode, blob, _ = info.split()
        data = b""
        if mode != "160000":
            data = subprocess.run(["git", "cat-file", "blob", blob], cwd=root, capture_output=True, check=True).stdout
        if found := problem(path, mode, data):
            print(f"{path!r} {found}", file=sys.stderr)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
