<!-- SPDX-License-Identifier: LGPL-2.1-only -->
# 0005. CI checks that every author has agreed to the CLA

Status: proposed, 2026-12-24; accepted once the pull request that adds it is merged.

## Context
Outside code may only go in under [CLA.md](../../CLA.md). harbormaster has no CLA, and rcad-kernel has one but no check, so this check is new.

## Decision
The `cla` job runs `scripts/cla_check.py` on every pull request. It fails unless the account that opened the pull request and the author of every commit are on the list `CLA-SIGNED.txt`.

- **The list and the script come from the branch the pull request goes into**, so a pull request cannot add its own author or loosen the script. If that branch has no list, only the accounts in the next point pass. If it has no script, the check fails. The one exception is the first pull request, onto the repo's first commit, which has no script yet: there the pull request's own copy runs.
- Three accounts need no CLA: the owner (`gpullela`), his automation account (`gigabot-rpi`) and `dependabot[bot]`.
- An account is a login and its number, and both must match, because [a login that is given up can be taken by someone else](https://docs.github.com/en/account-and-profile/concepts/username-changes).
- The names written in the commits do not count. The job asks GitHub's API which account each commit belongs to; a commit that belongs to none counts as not signed. It fails if GitHub does not list every commit.
- It looks at who opened the pull request, not at who caused the run, which can be somebody else.
- It runs on `pull_request`, where [a fork gets a read-only token and no secrets](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#pull_request), and may only read the repo. Text from the event reaches the shell [only through environment variables](https://docs.github.com/en/actions/reference/security/secure-use#use-an-intermediate-environment-variable).

## What it does not prove
- **Who wrote a commit.** GitHub [finds the account by the email address in the commit](https://docs.github.com/en/pull-requests/committing-changes-to-your-project/troubleshooting-commits/why-are-my-commits-linked-to-the-wrong-user), and anybody can type any address. A stranger still fails, because the account that opened the pull request cannot be typed in. But somebody on the list could pass off a stranger's commit as his own, or as the owner's.
- **That co-authors have agreed.** It does not read `Co-authored-by` lines.
- **That the workflow was left alone.** GitHub runs the pull request's own version of `.github/workflows/`, so a pull request can switch the check off. Whoever merges must look at every change there.
- That somebody had the right to agree, for example for an employer.

## Rejected
- `pull_request_target`, which a pull request cannot change: it runs with the repo's own rights, and one mistake would give those to a stranger.
- A ready-made bot such as [CLA Assistant](https://github.com/contributor-assistant/github-action): it needs `pull_request_target` and write access, and it is archived.
- Closing outside pull requests, as [harbormaster does](https://github.com/oakprow-labs/harbormaster/blob/89a4f9ef8cdf4687affaca2e3c225ff39af183ba/.github/workflows/close-outside-prs.yml): that also needs `pull_request_target`, and here the check already stops the merge.

## Consequences
- A new name goes on the list in `main` first, and then `main` is merged into `gpullela/dev`. Otherwise the next pull request from `gpullela/dev` into `main` fails.
- Revisit: when the first outside author wants to contribute.
