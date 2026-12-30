#!/usr/bin/env bash
set -euo pipefail

REPO="."
NEW_BRANCH=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --repo)
      REPO="${2:?Missing value for --repo}"
      shift 2
      ;;
    --new-branch)
      NEW_BRANCH="${2:?Missing value for --new-branch}"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 2
      ;;
  esac
done

if [[ -z "$NEW_BRANCH" ]]; then
  echo "Usage: $0 [--repo <path>] --new-branch <branch-name>" >&2
  exit 2
fi

if [[ "$NEW_BRANCH" == "main" ]]; then
  echo "Refusing to use 'main' as --new-branch." >&2
  exit 2
fi

if [[ -n "$(git -C "$REPO" status --porcelain)" ]]; then
  echo "Working tree in '$REPO' has uncommitted changes. Commit or stash before switching branches." >&2
  exit 1
fi

git -C "$REPO" fetch origin main --prune

CURRENT_BRANCH="$(git -C "$REPO" rev-parse --abbrev-ref HEAD)"

# Keep local main in sync with origin/main if it has no unpushed commits.
if git -C "$REPO" show-ref --verify --quiet refs/heads/main; then
  AHEAD_MAIN="$(git -C "$REPO" rev-list --count origin/main..main)"
  if [[ "$AHEAD_MAIN" -eq 0 && "$CURRENT_BRANCH" != "main" ]]; then
    git -C "$REPO" branch -f main origin/main >/dev/null
  fi
fi

if [[ "$CURRENT_BRANCH" == "main" ]]; then
  git -C "$REPO" checkout -b "$NEW_BRANCH" origin/main
  echo "Created and checked out '$NEW_BRANCH' from origin/main (kept 'main')."
  exit 0
fi

IS_MERGED=false
FORCE_DELETE=false

if git -C "$REPO" merge-base --is-ancestor "$CURRENT_BRANCH" origin/main; then
  IS_MERGED=true
elif command -v gh >/dev/null 2>&1; then
  GH_ERR_FILE="$(mktemp)"
  if MERGED_PR_COUNT="$(cd "$REPO" && gh pr list --head "$CURRENT_BRANCH" --state merged --json number --jq 'length' 2>"$GH_ERR_FILE")"; then
    rm -f "$GH_ERR_FILE"
  else
    echo "Warning: failed to query merged PRs via 'gh pr list' ($(tr '\n' ' ' < "$GH_ERR_FILE")). Treating '$CURRENT_BRANCH' as unmerged." >&2
    rm -f "$GH_ERR_FILE"
    MERGED_PR_COUNT=0
  fi
  if [[ "$MERGED_PR_COUNT" -gt 0 ]]; then
    # Only treat as safely merged if local branch isn't ahead of its remote tracking branch.
    if git -C "$REPO" show-ref --verify --quiet "refs/remotes/origin/$CURRENT_BRANCH"; then
      AHEAD_ORIGIN="$(git -C "$REPO" rev-list --count "origin/$CURRENT_BRANCH..$CURRENT_BRANCH")"
      if [[ "$AHEAD_ORIGIN" -eq 0 ]]; then
        IS_MERGED=true
        FORCE_DELETE=true
      fi
    else
      IS_MERGED=true
      FORCE_DELETE=true
    fi
  fi
fi

if [[ "$IS_MERGED" == "true" ]]; then
  if [[ "$NEW_BRANCH" == "$CURRENT_BRANCH" ]]; then
    git -C "$REPO" checkout -B "$NEW_BRANCH" origin/main
    echo "Reset merged branch '$CURRENT_BRANCH' to origin/main."
  else
    git -C "$REPO" checkout -b "$NEW_BRANCH" origin/main
    if [[ "$FORCE_DELETE" == "true" ]]; then
      git -C "$REPO" branch -D "$CURRENT_BRANCH"
    else
      git -C "$REPO" branch -d "$CURRENT_BRANCH"
    fi
    echo "Deleted merged branch '$CURRENT_BRANCH' and created '$NEW_BRANCH' from origin/main."
  fi
else
  echo "Current branch '$CURRENT_BRANCH' has unmerged work and was NOT deleted." >&2
  exit 3
fi
