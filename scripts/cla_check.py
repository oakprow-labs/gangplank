#!/usr/bin/env python3
# SPDX-License-Identifier: LGPL-2.1-only
"""Fails unless the authors of a pull request and of all its commits have agreed to CLA.md.

Usage: scripts/cla_check.py SIGNED COMMITS

SIGNED is CLA-SIGNED.txt from the branch the pull request goes into.
COMMITS is GitHub's comparison of that branch with the pull request: a JSON
object on each line, one for each page, with `total_commits` and `commits`.
PR_AUTHOR and PR_AUTHOR_ID name the account that opened the pull request.
"""

import json
import os
import sys
from pathlib import Path

# An account is its login and its number, and both must match: a login that is
# given up can be taken by someone else, the number cannot.
NO_CLA_NEEDED = {("gpullela", 41987728), ("gigabot-rpi", 328488783), ("dependabot[bot]", 49699333)}


def read_signed(text):
    accounts = set()
    for line in text.splitlines():
        if line.strip() and not line.startswith("#"):
            login, number = line.split()[:2]
            accounts.add((login.lower(), int(number)))
    return accounts


def read_commits(text):
    # Not splitlines(): GitHub's answer may hold other line break characters in a message.
    pages = [json.loads(line) for line in text.split("\n") if line]
    commits = {commit["sha"]: commit for page in pages for commit in page["commits"]}
    if not commits or len(commits) != pages[0]["total_commits"]:
        raise ValueError("GitHub did not list every commit of the pull request")
    return commits


def unsigned(pr_author, commits, signed):
    """The pull request and the commits whose author is not on the list, one line for each."""
    allowed = NO_CLA_NEEDED | signed
    found = []
    if pr_author not in allowed:
        found.append(f"the pull request: {pr_author[0]}")
    for sha, commit in commits.items():
        # GitHub finds the account by the commit's email address, and may find none.
        author = commit["author"]
        if not author:
            found.append(f"commit {sha}: no GitHub account has its author's email address")
        elif (author["login"].lower(), author["id"]) not in allowed:
            found.append(f"commit {sha}: {author['login']}")
    return found


def main(argv):
    signed_file, commits_file = map(Path, argv)
    signed = set()
    if signed_file.exists():
        signed = read_signed(signed_file.read_text())
    else:
        print("There is no list on the branch this goes into: only the accounts that need no CLA pass.")
    pr_author = (os.environ["PR_AUTHOR"].lower(), int(os.environ["PR_AUTHOR_ID"]))
    found = unsigned(pr_author, read_commits(commits_file.read_text()), signed)
    if found:
        print("Not signed yet (CONTRIBUTING.md says how):", *found, sep="\n  ")
        return 1
    print("Every author has signed the CLA or needs none.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
