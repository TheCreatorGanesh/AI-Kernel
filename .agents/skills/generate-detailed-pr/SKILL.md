---
name: generate-detailed-pr
description: >-
  Use this skill when the user asks to "create pr", or wants to create, edit,
  or update a GitHub Pull Request (PR) with a detailed description containing
  explanations and details of each individual commit.
---

# Generate Detailed PR Description

This skill automates the creation of a high-quality GitHub Pull Request (PR) description. It parses all commits between a base and head branch, guides the agent to write custom details explaining the purpose of each commit, and publishes the PR using the GitHub CLI (`gh`).

## Steps

1.  **Identify Branches & Repositories**:
    *   Determine the current branch (head branch) and target branch (base branch, e.g. `main`).
    *   Ensure that the local branch is pushed and up to date with the remote repository.

2.  **Extract Commit Details**:
    *   Run the extraction script:
        [generate_desc.py](./scripts/generate_desc.py)
        *Example command:*
        `python3 .agents/skills/generate-detailed-pr/scripts/generate_desc.py --base main --output-json pr_commits.json`
    *   Read the output JSON file (`pr_commits.json`) containing commit hashes, dates, authors, subjects, bodies, and file lists.

3.  **Generate Commit-by-Commit Summaries**:
    *   For each commit in the JSON:
        *   Analyze the commit subject, git commit body, and list of changed files.
        *   If the context is unclear, run `git show <commit_hash>` to inspect details of the code changes.
        *   Draft a clear 1-3 sentence explanation ("Commit Details & Purpose") describing *what* was changed and *why* (avoiding generic summaries like "updated file").

4.  **Assemble the PR Markdown Description**:
    *   Build a structured markdown document including:
        *   **Overview**: A concise summary of the overall pull request.
        *   **Key Features & Implementations**: Categorized lists of major changes (e.g., UI, Auth, Backend, Models).
        *   **Commit-by-Commit Details**: A numbered list of all commits containing:
            *   Commit abbreviated hash and date.
            *   Author.
            *   The custom-written "Commit Details & Purpose".
            *   The list of changed files with change status (Added, Modified, Deleted, Renamed).

5.  **Create or Edit the PR**:
    *   Verify if a PR already exists for the branch:
        `gh pr list --head <head-branch>`
    *   If no PR exists, create it:
        `gh pr create --base <base> --head <head> --title "<title>" --body-file <markdown_file_path>`
    *   If a PR already exists, update its body:
        `gh pr edit <pr_number> --body-file <markdown_file_path>`

6.  **Cleanup**:
    *   Delete the temporary `pr_commits.json` and markdown description files from the workspace.
