#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-only
"""Fails if a committed file is not plain text of a known kind, or lacks the licence line.

Usage: scripts/check_files.py BASE

Models, built programs and archives are kept out by listing what may go in.
Every commit that is not on BASE is read too: a file that a later commit
deletes stays in the history. Only the licence line may be added later.
"""

import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

KINDS = {".md", ".py", ".svg", ".toml", ".yml"}
NAMES = {".github/CODEOWNERS", ".gitignore", "CLA-SIGNED.txt"}
# Legal texts written by others, so they do not carry our licence line.
LEGAL_TEXTS = {"LICENSE", "CLA.md"}
LICENCE_LINE = re.compile(r"SPDX-License-Identifier: LGPL-2\.1-only( -->)?$")

ROOT = Path(__file__).resolve().parent.parent


def problem(path, mode, data, past=False):
    """What is wrong with one committed file, or None."""
    if mode not in ("100644", "100755"):
        return "is not a plain file"
    try:
        path.encode()
    except UnicodeEncodeError:
        return "has a name that is not UTF-8"
    if path not in NAMES | LEGAL_TEXTS and PurePosixPath(path).suffix not in KINDS:
        return "is not of a kind on the allow list in scripts/check_files.py"
    try:
        text = data.decode()
    except UnicodeDecodeError:
        return "is not plain text"
    if "\0" in text:
        return "is not plain text"
    if past or path in LEGAL_TEXTS:
        return None
    if not any(LICENCE_LINE.search(line) for line in text.splitlines()[:5]):
        return "has no licence line (SPDX) in its first five lines"
    return None


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, stdout=subprocess.PIPE, check=True).stdout


def entries(*listing):
    """The path, mode and blob of every file in one of git's listings.

    Bytes of a path that are not UTF-8 are kept, in a form that problem() cannot encode again.
    """
    for entry in git(*listing, "-z").decode(errors="surrogateescape").split("\0")[:-1]:
        info, path = entry.split("\t", 1)
        mode, *rest = info.split()
        # ls-files gives the blob and a stage number, ls-tree a type and the blob.
        yield path, mode, max(rest, key=len)


def main(argv):
    (base,) = argv
    now = dict.fromkeys(entries("ls-files", "--stage"), "")
    past = {}
    for commit in git("rev-list", "--reverse", "HEAD", f"^{base}", "--").decode().split():
        for entry in entries("ls-tree", "-r", commit):
            past.setdefault(entry, f", in commit {commit}: start a new branch without it")
    bad = 0
    for (path, mode, blob), where in [*now.items(), *past.items()]:
        data = b"" if mode == "160000" else git("cat-file", "blob", blob)
        if found := problem(path, mode, data, past=bool(where)):
            print(f"{path!r} {found}{where}", file=sys.stderr)
            bad += 1
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
