<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0005. CI checks that every author has agreed to the CLA

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
Outside code may only go in under [CLA.md](../../CLA.md). harbormaster has no CLA, and rcad-kernel has one but no check, so this check is new. Today only collaborators can open pull requests here, which is a setting of the repo. The check is for the day that changes.

## Decision
The `cla` job runs `scripts/cla_check.py` on every pull request. It fails unless the account that opened the pull request and the author of every commit are on the list `CLA-SIGNED.txt`.

- **The list and the script come from the branch the pull request goes into**, so a pull request cannot add its own author or loosen the script. Without a list, only the accounts in the next point pass; without a script, the check fails. The one exception is the first pull request, onto the repo's first commit: there its own copy runs.
- Three accounts need no CLA: the owner (`gpullela`), his automation account (`gigabot-rpi`) and `dependabot[bot]`. An account is a login and its number, because [a login that is given up can be taken by someone else](https://docs.github.com/en/account-and-profile/concepts/username-changes).
- Names written in commits do not count. GitHub's API says which account a commit belongs to; one that belongs to none is not signed.
- It runs on `pull_request`, where [a fork gets a read-only token and no secrets](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request), and may only read the repo.

## What it does not prove
- **Who wrote a commit.** GitHub [finds the account by the email address in the commit](https://docs.github.com/en/pull-requests/committing-changes-to-your-project/troubleshooting-commits/why-are-my-commits-linked-to-the-wrong-user), and anybody can type any address. A stranger still fails, because the account that opened the pull request cannot be typed in.
- **That co-authors have agreed.** It does not read `Co-authored-by` lines.
- **That the checks were left alone.** GitHub runs the pull request's own version of `.github/workflows/` and of `scripts/check_files.py`. Whoever merges must look at every change there.

## Rejected
- `pull_request_target`, which a pull request cannot change: it runs with the repo's own rights, and one mistake would give those to a stranger.
- A ready-made bot such as [CLA Assistant](https://github.com/contributor-assistant/github-action): it needs `pull_request_target` and write access, and it is archived.
- No check while only collaborators can open pull requests: it would have to be remembered on the day the setting changes.

## Consequences
- A new name goes on the list in `main` first, and then `main` is merged into `gpullela/dev`. Otherwise the next pull request from `gpullela/dev` into `main` fails.
- Revisit: when the first outside author wants to contribute.

Edit (2026-12-24): The exception for the first pull request is gone, because every branch has the script now. The point "That the checks were left alone" above no longer holds for `scripts/check_files.py`: CI now runs the base branch's copy of it, before anything the pull request brings, so a pull request cannot change that script, or what it imports, for its own check. Without the script on the base branch, that check fails too. What a pull request can still switch off:
- **Every check, by changing `.github/workflows/`**, because GitHub runs the pull request's own version. Whoever merges must still look at every change there.
- **The unit tests, the progress map check, the format check and the lint, even without that**, because they run code and settings that come with the pull request, wherever it puts them: `scripts/`, `pyproject.toml`, or a new file such as `unittest.py` or `ruff.toml` in the top folder. The file check, the `cla` job and the `gate` job run nothing from it.

Edit (2026-12-24): A change to `scripts/check_files.py` therefore takes effect one pull request later, on `main` as well: a new kind of file must be allowed on `main` before a pull request brings the first such file there. A pull request that deletes the script passes its own file check, but every later one fails until the workflow is changed too.
