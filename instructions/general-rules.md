# General Repository Rules

## Development Workflow
- Keep code modular and readable.
- Always add or update **both** unit tests and relevant integration tests (for API endpoints, database persistence, or cross-component flows) when implementing features or fixes, following the `integration-testing` skill (`.agents/skills/integration-testing/SKILL.md`).
- Ensure all automated tests (unit and integration) pass before committing code.
- Before making any file changes in a repository, follow the `git-branch-prep` skill (`.agents/skills/git-branch-prep/SKILL.md`): if the current branch (excluding `main`) is already merged into `origin/main`, delete it and create a new branch from `origin/main` before proceeding.

## Pull Request Guidelines
- For any pull request, ensure a detailed description is provided explaining the rationale behind the changes.
- Prefer using the `generate-detailed-pr` skill to automatically generate high-quality commit-by-commit descriptions.
- When working on a Jira ticket, follow the `jira-pr-sync` skill (`skills/jira-pr-sync/SKILL.md`): include the Jira ticket key in the PR title, post a comment with the PR link on the Jira ticket, and transition the ticket only to **In Review** (never **Done**).
- When resolving PR review comments, follow the `pr-comment-resolution` skill (`skills/pr-comment-resolution/SKILL.md`): always reply to each review comment explaining how it was fixed (with commit SHA) before marking the thread as resolved.

## AI Temporary Files
- All AI-generated temporary files, scratch notes, drafts, logs, investigation artifacts, and intermediate outputs must be stored in a repository-local `.temp/` directory.
- Do not create temporary files in source folders, project roots, or tracked application directories unless the user explicitly asks for them there.
- Keep `.temp/` dedicated to transient artifacts only and avoid mixing these files with production code or committed resources.

## Security & Ignore/Deny Rules
- **NEVER** read, open, search, cat, or modify `~/.zshrc` or any `.env*` file (`.env`, `.env.*`).
- **NEVER** run commands that print environment variables or secrets (`env`, `printenv`, `export`, `set`, or `echo $JIRA_*`).
