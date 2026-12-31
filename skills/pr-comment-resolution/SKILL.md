---
name: pr-comment-resolution
description: >-
  Resolve GitHub Pull Request review comments and CodeQL/bot alerts properly:
  fix each issue, verify tests and CI checks, reply to every review comment
  explaining how it was fixed (with commit SHA), and only then mark the
  review thread as resolved.
---

# PR Comment Resolution Workflow

Use this skill whenever the user asks to check, address, or resolve comments/reviews on a GitHub Pull Request.

## Mandatory Steps

1. **Fetch All Review Comments & Threads**:
   - List all review comments with their IDs, paths, lines, and bodies:
     ```bash
     gh api repos/<owner>/<repo>/pulls/<pr_number>/comments \
       --jq '.[] | {id: .id, path: .path, line: .line, orig_line: .original_line, user: .user.login, body: .body}'
     ```
   - Also check `gh pr view <pr_number> --repo <owner>/<repo> --json comments,reviews` for top-level PR comments and `gh pr checks <pr_number> --repo <owner>/<repo>` for CI/CodeQL status.

2. **Fix Each Issue & Verify Locally**:
   - Implement the required code changes cleanly.
   - Run formatting checks and all relevant automated tests before committing.
   - Commit and push the fixes to the PR branch.

3. **Reply to Every Review Comment Before Resolving**:
   - **NEVER** mark a review thread as resolved without first posting a reply explaining **how** the comment was addressed (including the commit SHA and what changed).
   - Post a reply to each comment using the REST API:
     ```bash
     gh api repos/<owner>/<repo>/pulls/<pr_number>/comments/<comment_id>/replies \
       -f body="Fixed in commit <short_sha>: <concise explanation of the change and why it resolves the issue>."
     ```

4. **Resolve Each Review Thread**:
   - Query unresolved review thread IDs via GraphQL:
     ```bash
     gh api graphql -f query='query {
       repository(owner: "<owner>", name: "<repo>") {
         pullRequest(number: <pr_number>) {
           reviewThreads(first: 50) {
             nodes { id isResolved path line }
           }
         }
       }
     }'
     ```
   - Resolve each addressed thread via `resolveReviewThread`:
     ```bash
     gh api graphql -f query='mutation {
       resolveReviewThread(input: {threadId: "<thread_id>"}) {
         thread { id isResolved }
       }
     }'
     ```

5. **Re-check CI / CodeQL**:
   - Verify `gh pr checks <pr_number> --repo <owner>/<repo>` after pushing so no new alerts or failures remain.
