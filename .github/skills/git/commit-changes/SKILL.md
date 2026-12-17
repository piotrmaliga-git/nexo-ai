---
name: commit-changes
description: Create Git commits using this repository's conventional commit message rules.
---

# Commit changes

When asked to commit changes:

1. Inspect the workspace status and staged and unstaged changes. Stage only the files requested by the user; stage everything only if they ask for all changes.
2. Keep unrelated pre-staged changes out of the commit and preserve them in the index. For a commit consisting of complete files at their current worktree contents, use `git commit --only -m "<message>" -- <requested paths>` so unrelated index entries are not included. For requested new files, stage only those paths and include them in the `--only` path list. If a requested file is partially staged or its staged content differs from the intended commit, do not use `--only`; preserve the staged/worktree distinction and ask for guidance if the requested commit cannot be isolated safely.
3. Look for coherent groups by purpose, change type, and affected files. When appropriate, stage and commit groups separately to create a clear history. Keep dependent changes together, including their tests and documentation, and follow any explicit user instructions about grouping.
4. Write each commit message conforming to `@commitlint/config-conventional`. Use one of these types: `feat`, `fix`, `docs`, `style`, `refactor`, `perf`, `test`, `build`, `ci`, `chore`, or `revert`. Keep the header at most 200 characters; this project's Commitlint limit deliberately overrides the 100-character default of `@commitlint/config-conventional`. Apply the Caveman-inspired style to the commit message: use a concise, specific subject with an action and the changed object, such as `feat: add caveman response style`. Remove filler without sacrificing accuracy; add a body when needed to explain important context. Do not invent changes or abbreviate names, paths, or technical terms in ways that obscure meaning. This applies to commit messages only and does not activate caveman mode for the conversation.
5. Include any trailers the user or the runtime requires (for example `Co-authored-by:`) and let the local `commit-msg` hook validate each message when configured. Do not bypass the hook.
6. Verify the commit contents and that unrelated staged and unstaged changes remain intact. Do not push unless explicitly requested.

If the target project documents Commitlint setup (for example in `docs/technical/technical-requirements.md`), follow it. Otherwise the Commitlint dependencies and local hook may not be installed yet; still write conforming messages and do not add tooling unless asked.
