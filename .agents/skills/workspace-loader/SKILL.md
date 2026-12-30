---
name: workspace-loader
description: >-
  Discover and load all folders from a multi-root .code-workspace file (such as
  SMS.code-workspace) so every repository in the workspace is visible to the
  agent session. Use when the user references multiple repos, "the workspace",
  or sibling folders not listed in Active Workspaces.
---

# Multi-Root Workspace Loader

When a multi-root `.code-workspace` file is open in the IDE, the agent session may only receive the first folder in `Active Workspaces`. Use this skill to discover and inspect all folders defined in the `.code-workspace` file.

## Automatic Loading (New Sessions)

A `SessionStart` hook in `.agents/hooks.json` runs `.agents/scripts/load-workspace-folders.py` at the start of each new session, automatically injecting all matching `.code-workspace` folders and their paths into the conversation context.

## Manual Loading (Current Session)

If you need to reload or inspect the workspace folders mid-session, run:

```bash
python3 .agents/scripts/load-workspace-folders.py --print-markdown
```

If the `.code-workspace` file lives in the parent directory (e.g. `../*.code-workspace`) and the sandbox blocks parent directory access, re-run the command with `BypassSandbox: true`.

## Working Across Sibling Folders

- Always resolve each folder's `path` relative to the `.code-workspace` file's directory.
- `read_file` can read files in those resolved paths directly.
- Shell commands targeting sibling folders outside the primary workspace root may fail in Standard Sandbox Mode with `Operation not permitted`; when that happens, retry the command with `BypassSandbox: true` (keeping `toolSummary` identical).
