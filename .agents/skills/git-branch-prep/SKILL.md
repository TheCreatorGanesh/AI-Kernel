---
name: git-branch-prep
description: >-
  Prepare a clean feature branch before making changes in any repository.
  Deletes the current local branch (never deletes main) if it is already merged
  into origin/main, creates a new branch from origin/main, and then proceeds
  with the changes.
---

# Git Branch Preparation Before Making Changes

Run this workflow **before** editing or creating files in any repository.

## Steps

1. Choose a descriptive branch name for the requested change (e.g., `feat/...`, `fix/...`, `chore/...`).
2. Run `prepare-branch.sh` against the target repository (use `BypassSandbox: true` since `.git` lockfiles and `git fetch` require it):

   ```bash
   bash /Users/ganeshm/Desktop/SourceCode/AI-Kernel/.agents/scripts/prepare-branch.sh --repo <repo-path> --new-branch <new-branch-name>
   ```

3. **Behavior of the script:**
   - Aborts if the working tree has uncommitted changes.
   - Fetches `origin/main` and updates local `main` if it has no unpushed commits.
   - If currently on `main`: keeps `main` and checks out `<new-branch-name>` from `origin/main`.
   - If currently on another branch that is already merged (or squash-merged via a merged GitHub PR with no unpushed local commits) into `origin/main`: creates `<new-branch-name>` from `origin/main` and deletes the old merged branch.
   - If currently on a branch with unmerged work (exit code `3`): does **not** delete it. Proceed on the current branch if continuing that work, or ask the user before switching.
4. Once on the target branch, proceed with making the requested changes.
