<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0006. A code owners file that covers itself

Status: accepted, 2026-12-26.

## Context

There was no `CODEOWNERS` file. `main` needs one approval, from anybody with write access. GitHub reads the file from the [base branch](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners) of a pull request, and the last matching line wins.

## Decision

- `.github/CODEOWNERS` names `@gpullela` for every file.
- The lines for `.github/`, the workflows and the file itself stand last, so that a line added above them cannot give these to somebody else.
- A code owner's approval is meant for `main` only. An administrator switches it on by hand in the ruleset of `main`; on 2026-12-26 it was still off. The ruleset of `gpullela/dev` does not ask for it.

## Rejected

- Code owner reviews on `gpullela/dev`: with an owner for every file, every small fix would wait for the owner.
- A push ruleset that refuses pushes to these paths: GitHub offers it for [private and internal repositories](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/creating-rulesets-for-a-repository) only, and this one is public.
- Naming only `.github/` in the file: a second person with write access could then approve any other change into `main`.

## Consequences

- The file only asks for reviews. They are enforced once the file is on `main` and "Require review from Code Owners" is on in its ruleset. That setting is not in the repository, and only an administrator can change it.
- Until the ruleset of `main` also dismisses stale approvals, a commit pushed after the approval is merged with it.
- A pull request into `main` that the only owner opens cannot get the approval, because GitHub does not let authors approve their own.
- A change to `.github/` can be merged into `gpullela/dev` without the owner. If that should end, the ["Required reviewers" rule](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/available-rules-for-rulesets) can ask a team for file patterns.
- An owner without write access is ignored by GitHub.

Revisit: when another person gets write access or should own a part of the code; add a line above the last block.
