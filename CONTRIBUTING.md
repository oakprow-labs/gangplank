<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# Contributing

- Every change goes through a pull request, small enough to review in 20 to 30 minutes. Nobody pushes to `main` or `gpullela/dev`. Open yours into `gpullela/dev`.
- [Sign every commit](https://docs.github.com/en/authentication/managing-commit-signature-verification/signing-commits); unsigned commits are refused.
- Write the test first. A choice that could have gone another way gets a short note in [docs/adr/](docs/adr/).
- A change to what gangplank does updates its line in [docs/PROGRESS.md](docs/PROGRESS.md).

## The contributor agreement (CLA)

Everyone who wrote part of a change, co-authors included, must agree to [CLA.md](CLA.md) before it is merged. The `cla` check stays red until then.

1. Read [CLA.md](CLA.md). If you agree, say so in a comment on your pull request, from the GitHub account you commit with.
2. The owner adds your account to [CLA-SIGNED.txt](CLA-SIGNED.txt) on `main`, and brings `main` into `gpullela/dev`.
3. The owner runs the `cla` check again.

Your commits must use an email address that belongs to your GitHub account. You need to agree only once. An open pull request is no promise that it will be reviewed or merged.

## Checks

CI runs these. The first three need only git, bash and Python 3.12 or newer; none needs Open CASCADE.

```
python3 -m unittest discover -s scripts
python3 scripts/progress_map.py --check
python3 scripts/check_files.py origin/gpullela/dev
ruff format --diff
ruff check
```

The version of [ruff](https://docs.astral.sh/ruff/) is in [ci.yml](.github/workflows/ci.yml).

CI takes `check_files.py` from the branch the pull request goes into, so that a pull request cannot change it for itself. A change to that script, such as a new kind of file, works from the next pull request on; for pull requests into `main`, once the change is on `main`.

## What never goes in

- Files, headers or help texts from Open CASCADE, `ocp`, VTK or FreeImage.
- CAD models of any kind, `.brep` files included, and Open CASCADE's log output.
- Built programs, container images and bundles.
- Code from rcad-kernel, or copied from any other project. The one exception is the heatmap script ([ADR 0004](docs/adr/0004-heatmap-from-harbormaster.md)).

`scripts/check_files.py` accepts only a few kinds of plain text file, each with the line `SPDX-License-Identifier: LGPL-2.1-only` near its top. It cannot tell where a text came from, so that part is up to you.

It reads every new commit, because a file that a later commit deletes stays in the history. If a file like this was ever committed, that branch is not merged: start a new one without it. Run the check before you push, because GitHub [keeps the commits of every pull request](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository).
