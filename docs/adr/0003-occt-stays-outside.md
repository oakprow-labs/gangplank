<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0003. OCCT is never in CI and never shipped

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
Whoever gives out copies of an LGPL library takes on duties, such as offering its source code with a built copy (section 4 of the [licence](../../LICENSE)). gangplank only needs OCCT to be there when somebody runs it.

## Decision
- The person who runs gangplank installs OCCT. The repo holds a list of package names and versions, not the packages.
- CI does not install OCCT, and no CI cache or artifact holds it. CI runs the format check, the lint and the tests that need no OCCT.
- There is no container image, bundle or installer.

## Rejected
- A CI job that installs OCCT and makes the shapes. It would catch a broken update early, but its caches and artifacts would hold copies of OCCT.
- A ready-made container image. It would be easier to run, and it would make us somebody who gives out OCCT.

## Consequences
- CI cannot tell whether gangplank works with OCCT. Somebody has to run it by hand and say so in the pull request.
- Revisit: if hand runs miss breaks too often.
