<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0004. The heatmap script comes from harbormaster

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
The owner wants a tiny picture of progress in the README, made the way harbormaster makes its own.

## Decision
`scripts/progress_map.py` and its test are copied from harbormaster ([script](https://github.com/oakprow-labs/harbormaster/blob/857eda518f958e99423535a40815daad62359583/scripts/progress_map.py)) and changed as little as possible. harbormaster is under the PolyForm licences. Both repos have the same owner, and he releases this copy here under LGPL-2.1-only.

What changed:
- one map, light and dark: no score badge, no map for the next release, and no `Next release` line on the page;
- 600 × 150 instead of 900 × 540, for a handful of rows;
- the licence line in the script and in the pictures;
- the score is worked out for one area at a time, and the code is laid out as ruff wants it.

The table, the states, the weights, the colours and the layout are the same.

## Rejected
- A new script: a second look to keep up, for the same picture.
- Fetching the script from harbormaster in CI: a change there could break this repo.

## Consequences
- A fix in one repo has to be copied to the other by hand.
- The layout has room for about four areas. For more, raise `WIDTH` and `HEIGHT`.
