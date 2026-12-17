---
name: merge-rebase
description: Integrate a source branch into a target branch by letting the user choose a merge commit or rebase.
---

# Merge and rebase changes

When asked to integrate branch changes, offer the integration strategy as an explicit user choice before modifying any branch or commit:

- **Traditional merge**: merge the source branch into the target and preserve both histories with a merge commit.
- **Rebase**: replay the source branch's commits on top of the target, then fast-forward the target to the rebased source.

Use the `ask_user` interaction with a single required-choice field named `strategy` and the options `merge` and `rebase`. Do not select a default. Wait for the user's answer; do not run either operation while the choice is pending. If the user declines or cancels, stop without changing the repository.

Before acting:

1. Inspect `git status --short`, the current branch, and local branch names. Identify the source and target branches from the request; if either is unclear, ask the user to identify it.
2. Stop and report if the worktree has staged, unstaged, or untracked changes. Do not stash, discard, commit, or move those changes without explicit authorization.
3. Confirm both branches exist locally and that the target is the intended integration branch. Do not fetch, push, or change remotes unless requested.
4. Present both strategies and get the user's choice even if the request says to "merge" generically. If the user already explicitly chose a strategy, confirm that choice through the same interaction before proceeding.

After the user chooses:

- For **Traditional merge**, check out the target branch and merge the source with `git merge --no-ff <source>`. This preserves a merge commit, including when a fast-forward would otherwise be possible.
- For **Rebase**, check out the source branch and run `git rebase <target>`. If it succeeds, check out the target and run `git merge --ff-only <source>` so the target includes the rebased commits without creating a merge commit.
- If conflicts occur, stop at the conflict and explain the affected files and safe next steps. Do not resolve conflicts by guessing, and do not abort or continue the operation without the user's direction.
- If an operation fails, report the exact failure and repository state. Do not claim success or run cleanup commands that could discard work.
- Do not push. Rebasing can rewrite source commit IDs; never force-push or update a remote without a separate explicit request and confirmation.

On success, report the chosen strategy, source and target branches, resulting commit, and any checks run. Leave the user on the target branch.
