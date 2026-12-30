#!/usr/bin/env python3
"""SessionStart hook & CLI helper to discover multi-root .code-workspace folders."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path


def strip_jsonc(text: str) -> str:
    """Remove // line comments and trailing commas from JSONC."""
    text = re.sub(r"//.*?$", "", text, flags=re.MULTILINE)
    text = re.sub(r",(\s*[}\]])", r"\1", text)
    return text


def load_workspace_json(path: Path) -> dict | None:
    """Load a .code-workspace JSON/JSONC file."""
    try:
        raw = path.read_text(encoding="utf-8")
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return json.loads(strip_jsonc(raw))
    except Exception:
        return None


def get_git_branch(folder: Path) -> str | None:
    """Return current git branch name if folder is a git repo."""
    if not (folder / ".git").exists():
        return None
    try:
        res = subprocess.run(
            ["git", "-C", str(folder), "rev-parse", "--abbrev-ref", "HEAD"],
            capture_output=True,
            text=True,
            timeout=2,
            check=False,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return None


def find_matching_workspaces(roots: list[Path]) -> list[tuple[Path, list[dict]]]:
    """Find .code-workspace files in roots or their parent dirs that reference a root."""
    candidates: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        for search_dir in (root, root.parent):
            if not search_dir.is_dir():
                continue
            try:
                for entry in sorted(search_dir.glob("*.code-workspace")):
                    resolved = entry.resolve()
                    if resolved not in seen:
                        seen.add(resolved)
                        candidates.append(resolved)
            except OSError:
                continue

    resolved_roots = {r.resolve() for r in roots}
    matches: list[tuple[Path, list[dict]]] = []

    for ws_file in candidates:
        data = load_workspace_json(ws_file)
        if not isinstance(data, dict):
            continue
        folders = data.get("folders")
        if not isinstance(folders, list) or not folders:
            continue

        resolved_folders: list[dict] = []
        includes_root = False
        for item in folders:
            if not isinstance(item, dict) or "path" not in item:
                continue
            folder_path = (ws_file.parent / item["path"]).resolve()
            if folder_path in resolved_roots:
                includes_root = True
            name = item.get("name") or folder_path.name
            resolved_folders.append(
                {
                    "name": name,
                    "path": folder_path,
                    "exists": folder_path.is_dir(),
                    "branch": get_git_branch(folder_path) if folder_path.is_dir() else None,
                }
            )

        if includes_root and resolved_folders:
            matches.append((ws_file, resolved_folders))

    return matches


def format_summary(matches: list[tuple[Path, list[dict]]]) -> str:
    """Format discovered workspace folders as a concise system message."""
    lines = [
        "Multi-root VS Code workspace detected. Treat all folders below as part of the user's active project workspace:"
    ]
    for ws_file, folders in matches:
        lines.append(f"\nWorkspace file: {ws_file}")
        for f in folders:
            status = "missing" if not f["exists"] else (f"git branch: {f['branch']}" if f["branch"] else "exists")
            lines.append(f"- {f['name']}: {f['path']} ({status})")
    lines.append(
        "\nNote: Folders outside the primary sandbox root may require BypassSandbox: true for shell commands if blocked by the sandbox."
    )
    return "\n".join(lines)


def main() -> int:
    print_markdown = "--print-markdown" in sys.argv

    roots: list[Path] = []
    if not sys.stdin.isatty():
        try:
            payload = json.load(sys.stdin)
            for p in payload.get("workspacePaths") or []:
                roots.append(Path(p))
            if not roots and payload.get("cwd"):
                roots.append(Path(payload["cwd"]))
        except Exception:
            pass

    if not roots:
        # Fallback: <repo>/.agents/scripts/load-workspace-folders.py -> <repo>
        roots.append(Path(__file__).resolve().parent.parent.parent)

    matches = find_matching_workspaces(roots)
    if not matches:
        if print_markdown:
            print("No matching .code-workspace file found.")
        else:
            print("{}")
        return 0

    summary = format_summary(matches)
    if print_markdown:
        print(summary)
    else:
        print(json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": summary}}]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
