---
name: jira-pr-sync
description: >-
  Enforce Jira ticket key in GitHub Pull Request titles and automatically post
  a comment with the PR link on the Jira ticket (plus transition ticket status)
  when creating or merging a PR for a Jira issue.
---

# Jira–PR Sync Skill

Use this skill whenever creating or updating a GitHub Pull Request for a Jira ticket (e.g., `IS-6`, `PROJ-123`).

## Workflow

### 1. Include the Jira Ticket Key in the PR Title
- Every PR associated with a Jira ticket **must** include the exact ticket key in its title.
- Preferred formats:
  - Conventional commit style: `<type>(<TICKET-KEY>): <concise summary>` (e.g., `chore(IS-6): add Husky.Net pre-commit formatting and Gitleaks secret scan`)
  - Bracketed prefix style: `[<TICKET-KEY>] <concise summary>` (e.g., `[IS-6] Set up local pre-commit hook with Husky.Net`)
- Also reference the ticket key in the PR description's **Overview** section, and use the `generate-detailed-pr` skill for commit-by-commit details.

### 2. Post the PR Link as a Comment on the Jira Ticket
Immediately after `gh pr create` succeeds and returns `<PR_URL>`, add a comment on the Jira ticket using the `jira` skill's `scripts/jira-api.sh` (never raw `curl` or inline credentials):

```bash
/Users/ganeshm/Desktop/SourceCode/AI-Kernel/skills/jira/scripts/jira-api.sh \
  POST /rest/api/3/issue/<TICKET-KEY>/comment '{
    "body": {
      "type": "doc",
      "version": 1,
      "content": [
        {
          "type": "paragraph",
          "content": [
            { "type": "text", "text": "Pull Request created: " },
            {
              "type": "text",
              "text": "<PR_TITLE> (<PR_URL>)",
              "marks": [
                { "type": "link", "attrs": { "href": "<PR_URL>" } }
              ]
            }
          ]
        },
        {
          "type": "paragraph",
          "content": [
            { "type": "text", "text": "Repository: <REPO_NAME> | Branch: <BRANCH_NAME>" }
          ]
        }
      ]
    }
  }'
```

### 3. Transition Jira Ticket Status
- List available transitions:
  ```bash
  /Users/ganeshm/Desktop/SourceCode/AI-Kernel/skills/jira/scripts/jira-api.sh \
    GET /rest/api/3/issue/<TICKET-KEY>/transitions
  ```
- Transition to **In Review** when the PR is opened, or **Done** once the PR is merged:
  ```bash
  /Users/ganeshm/Desktop/SourceCode/AI-Kernel/skills/jira/scripts/jira-api.sh \
    POST /rest/api/3/issue/<TICKET-KEY>/transitions '{"transition":{"id":"<TRANSITION_ID>"}}'
  ```
