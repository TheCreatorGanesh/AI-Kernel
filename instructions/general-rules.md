# General Repository Rules

## Development Workflow
- Keep code modular and readable.
- Ensure all automated tests pass before committing code.
- Before making any file changes in a repository, follow the `git-branch-prep` skill (`.agents/skills/git-branch-prep/SKILL.md`): if the current branch (excluding `main`) is already merged into `origin/main`, delete it and create a new branch from `origin/main` before proceeding.

## Pull Request Guidelines
- For any pull request, ensure a detailed description is provided explaining the rationale behind the changes.
- Prefer using the `generate-detailed-pr` skill to automatically generate high-quality commit-by-commit descriptions.

## AI Temporary Files
- All AI-generated temporary files, scratch notes, drafts, logs, investigation artifacts, and intermediate outputs must be stored in a repository-local `.temp/` directory.
- Do not create temporary files in source folders, project roots, or tracked application directories unless the user explicitly asks for them there.
- Keep `.temp/` dedicated to transient artifacts only and avoid mixing these files with production code or committed resources.

## Security & Ignore/Deny Rules
- **NEVER** read, open, search, cat, or modify `~/.zshrc` or any `.env*` file (`.env`, `.env.*`).
- **NEVER** run commands that print environment variables or secrets (`env`, `printenv`, `export`, `set`, or `echo $JIRA_*`).
