<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0001. gangplank is under LGPL 2.1 only

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
gangplank calls Open CASCADE (OCCT), which is under version 2.1 of the LGPL [with an exception of its own](https://github.com/CadQuery/OCP#license). The licence text lets an author allow only that version, or "any later version" too.

## Decision
gangplank's own code is under [LGPL-2.1-only](https://spdx.org/licenses/LGPL-2.1-only.html). Every file that can hold a comment says so in its first lines, and CI checks it. [LICENSE](../../LICENSE) and [CLA.md](../../CLA.md) are the exceptions: others wrote those texts, so our licence line does not belong on them.

## Rejected
- "2.1 or later". Today it gains nothing, because all the code has one owner, who can add later versions at any time. Taking them away again would not reach copies already given out.

## Consequences
- Code under LGPL-3.0, or under Apache-2.0, cannot be copied in here without a new decision.
- Revisit: before the first outside code goes in, because after that a change may need other people's consent.
