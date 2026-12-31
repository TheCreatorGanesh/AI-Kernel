---
name: integration-testing
description: >-
  Ensure relevant integration tests are added alongside unit tests whenever
  implementing or modifying API endpoints, database persistence, or
  cross-component workflows.
---

# Integration Testing Checklist

Whenever you implement or modify a feature (especially Jira stories/tasks involving HTTP endpoints, auth flows, or persistence), **do not stop at unit tests**:

1. **Inspect existing integration test projects** in the target repository (e.g., `tests/*.IntegrationTests` and `tests/*.PersistenceTests`) and check CI workflows (`.github/workflows/ci-integration-tests.yml`) to see how they run.
2. **Add relevant integration tests** covering:
   - HTTP contract & status codes (valid requests, malformed payloads, auth/error responses, headers).
   - End-to-end flows across endpoints and persistence (e.g., seeding temporary test records with cleanup in `IAsyncLifetime.DisposeAsync` when a live DB is reachable, and guarding gracefully when external services are unavailable).
   - Repository / SQL persistence behavior if queries or migrations changed.
3. **Build and run** all test projects (`UnitTests`, `IntegrationTests`, `PersistenceTests`) before committing and opening a PR.
