---
name: jira
description: >-
  Interact with the Jira REST API v3 for Jira tickets, issues, JQL searches,
  comments, and status transitions using scripts/jira-api.sh with credentials
  loaded silently from ~/.zshrc. Use whenever the user asks to view, search,
  create, update, comment on, or transition Jira issues.
---

# Jira REST API v3 Skill

Use this skill for all Jira operations (fetching issues, running JQL searches,
creating issues, adding comments, and transitioning issue statuses).

## Mandatory Execution Rule

**ALWAYS** use `scripts/jira-api.sh` (relative to this `jira` skill directory)
for every Jira API request. Never construct raw `curl` commands with
credentials or inline tokens.

```bash
./scripts/jira-api.sh <HTTP_METHOD> <ENDPOINT_PATH> [JSON_PAYLOAD]
```

- `scripts/jira-api.sh` silently sources `~/.zshrc`, validates that `JIRA_URL`,
  `JIRA_USERNAME`, and `JIRA_API_TOKEN` are set (without ever printing their
  values), and executes `curl -sS -f` against `${JIRA_URL%/}${ENDPOINT_PATH}`.
- Pass `Content-Type: application/json` automatically by supplying the third
  `JSON_PAYLOAD` argument when sending a request body.

## Strict Security Rules

1. **NEVER** read, open, search, cat, or modify `~/.zshrc` or any `.env*` file.
2. **NEVER** run raw `curl -u ...` or pass `JIRA_API_TOKEN` / `JIRA_USERNAME`
   directly on the command line outside `scripts/jira-api.sh`.
3. **NEVER** run commands that print environment variables or secrets,
   including `env`, `printenv`, `export`, `set`, or `echo $JIRA_API_TOKEN`
   (or `echo $JIRA_USERNAME`, `echo $JIRA_URL`).
4. If `scripts/jira-api.sh` reports a missing variable, inform the user which
   variable name is missing and ask them to configure it in `~/.zshrc`
   themselves.

## Common Jira REST API v3 Examples

All examples assume you are running from the skill directory (or invoking the
resolved path to `scripts/jira-api.sh`).

### 1. JQL Search (`POST /rest/api/3/search/jql`)

```bash
./scripts/jira-api.sh POST /rest/api/3/search/jql \
  '{"jql":"project = PROJ ORDER BY updated DESC","maxResults":20,"fields":["summary","status","assignee","priority"]}'
```

### 2. Fetch an Issue (`GET /rest/api/3/issue/{key}`)

```bash
./scripts/jira-api.sh GET /rest/api/3/issue/PROJ-123
```

To limit returned fields:

```bash
./scripts/jira-api.sh GET "/rest/api/3/issue/PROJ-123?fields=summary,status,description,comment"
```

### 3. Create an Issue (`POST /rest/api/3/issue`)

**Issue Creation Defaults & Field Rules:**
- **Assignee**: Always set `assignee` to the reporter/creator by default (`GET /rest/api/3/myself` -> `accountId`) unless the user explicitly specifies another assignee. (Do not leave `assignee` unset, or Jira may default it to the project lead.)
- **Acceptance Criteria**: Always check the project/issue type's dedicated `Acceptance Criteria` custom field via `GET /rest/api/3/issue/{key}/editmeta` or `GET /rest/api/3/issue/createmeta/{projectKey}/issuetypes/{issueTypeId}` (for example, `customfield_10042` on `IS` Stories) and populate that field using ADF instead of appending Acceptance Criteria to `description`.

Jira REST API v3 uses Atlassian Document Format (ADF) for `description` and `Acceptance Criteria`:

```bash
./scripts/jira-api.sh POST /rest/api/3/issue '{
  "fields": {
    "project": { "key": "PROJ" },
    "summary": "Fix authentication timeout on token refresh",
    "issuetype": { "name": "Story" },
    "assignee": { "accountId": "<creator-account-id>" },
    "description": {
      "type": "doc",
      "version": 1,
      "content": [
        {
          "type": "paragraph",
          "content": [
            { "type": "text", "text": "Detailed description of the issue." }
          ]
        }
      ]
    },
    "customfield_10042": {
      "type": "doc",
      "version": 1,
      "content": [
        {
          "type": "bulletList",
          "content": [
            {
              "type": "listItem",
              "content": [
                {
                  "type": "paragraph",
                  "content": [
                    { "type": "text", "text": "Testable acceptance criterion." }
                  ]
                }
              ]
            }
          ]
        }
      ]
    }
  }
}'
```

### 4. Add a Comment (`POST /rest/api/3/issue/{key}/comment`)

Comments in REST API v3 also use ADF:

```bash
./scripts/jira-api.sh POST /rest/api/3/issue/PROJ-123/comment '{
  "body": {
    "type": "doc",
    "version": 1,
    "content": [
      {
        "type": "paragraph",
        "content": [
          { "type": "text", "text": "Investigated root cause; fix is in progress." }
        ]
      }
    ]
  }
}'
```

### 5. Transition Issue Status (`GET` & `POST /rest/api/3/issue/{key}/transitions`)

First, list available transitions to find the target transition `id`:

```bash
./scripts/jira-api.sh GET /rest/api/3/issue/PROJ-123/transitions
```

Then execute the transition using its `id`:

```bash
./scripts/jira-api.sh POST /rest/api/3/issue/PROJ-123/transitions '{"transition":{"id":"31"}}'
```
