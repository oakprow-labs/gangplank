<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# Progress

What gangplank does today, one line for each feature. The picture in the README is drawn from the table below by `scripts/progress_map.py`. Run it after changing this page and commit the two pictures with the change; CI fails if they are out of date.

## States

The states and their weights are the ones [harbormaster](https://github.com/oakprow-labs/harbormaster/blob/main/docs/PROGRESS.md) uses.

| State | Weight | Meaning |
|---|---|---|
| verified | 1 | A test checks it against something outside gangplank: a formula, or values worked by hand. |
| unchecked | ½ | It is written, but nothing outside gangplank has checked it, or it has not met real use yet. |
| partial | ¼ | Part of it is written. |
| broken | 0 | It is known to give wrong results. |
| missing | 0 | Nothing is written yet. |

The percentage of an area is the mean weight of its features. No release is planned, so Release says `none`.

## Features

| Area | Feature | State | Release | Evidence |
|---|---|---|---|---|
| shapes | Box, box with a round hole, cylinder, cone, torus | missing | none | not written |
| shapes | One body with a spline face | missing | none | not written |
| results | A text `.brep` file for each shape | missing | none | not written |
| results | Validity, volume and area of each shape | missing | none | not written |
| results | Record of the commit and the OCCT version | missing | none | not written |
| results | List of packages by name and version | missing | none | not written |
| repo | CI: format, lint, tests, file check, this page's picture | unchecked | none | `scripts/test_check_files.py`, `scripts/test_progress_map.py`: small cases worked by hand; the workflow has not run on `main` yet |
| repo | CLA check | unchecked | none | `scripts/test_cla_check.py`: made-up accounts; it has not met a real outside pull request yet |
