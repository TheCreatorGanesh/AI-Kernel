---
name: repo-context-docs
description: >-
  Generate or update concise, AI- and engineer-friendly repository context
  documentation (docs/business-logic.md and per-table docs/database/ files)
  grounded in source code and SQL migrations. Trigger when the user says
  "create documentation", "update documentation", "document business logic",
  "document db tables", or asks to document domain rules, validation order,
  security invariants, error mappings, or database schemas.
---

# Repository Context Documentation Skill

Use this skill whenever the user asks to document business logic, domain rules, or AI context for a service/repository — or when updating `docs/business-logic.md` after changing behavior.

## Core Principles

1. **Ground Every Claim in Source Code**: Read the actual service, controller, helper, configuration, and repository implementations before writing. Never infer or invent rules, lifetimes, or error codes.
2. **Write for Fast Scanning (Engineers & AI Agents)**: Prefer crisp bullet lists, ordered validation steps, and summary tables over long prose so a reader can rebuild accurate mental context in under a minute.
3. **Always Link Source Files**: Include the relative source path (e.g., `Source: src/.../OAuthTokenService.cs`) at the top of each section so readers know where each rule lives.
4. **Keep Secrets Out**: Never paste real credentials, tokens, or `.env` values into documentation.

## Procedure

### 1. Discover & Read Relevant Code
Identify and read in parallel:
- Core application/domain services containing orchestration and branching rules.
- Controllers/endpoints defining routes, HTTP status codes, content-type rules, and auth attributes.
- Security/crypto helpers, token generators, and configuration option classes (for defaults, fallbacks, and validation exceptions).
- Existing `README.md` and `docs/` files to match repository conventions and avoid duplicating existing guides (e.g., link to a migration guide instead of copying it).

### 2. Choose the Output Location
- Place business logic docs in the repository's `docs/` folder (default: `docs/business-logic.md`; for large multi-domain repos, split by domain such as `docs/business-logic/<domain>.md`).
- Place database docs in `docs/database/`:
  - `docs/database/README.md` — DB init settings/extensions, Mermaid ER diagram, table index, and note on custom functions/procedures/triggers.
  - `docs/database/tables/<table_name>.md` — **one file per table**.
- Link both `docs/business-logic.md` and `docs/database/README.md` from the repository's `README.md`.

### 3. Business Logic Document Structure (`docs/business-logic.md`)
Include the sections that apply to the codebase:

1. **Title & Purpose** — 1–2 sentences explaining what the document covers and that it is intended for engineers and AI agents.
2. **Architecture & Core Invariants** — Numbered list of non-negotiable rules (e.g., zero password storage, DB-backed checks, signing/hashing algorithms, required config validation).
3. **Flows & Endpoints (one section per service/domain)** — For each flow:
   - Exact route(s) and HTTP method(s), plus deprecation status if applicable.
   - **Strict Validation Order** (numbered steps noting exact comparisons, e.g., case sensitivity, ordinal match, required fields).
   - **State / Persistence Rules** (single-use consumption, rotation, reuse/chain invalidation, async/audit side effects).
   - **Error Mapping** (exact HTTP status codes + error codes/reasons, noting subtle rules like returning `200 OK` for anti-enumeration or `400` instead of `415`).
4. **Lifetimes, Limits & Claims Table** — Compact Markdown table capturing TTLs, sizes, audiences/scopes, or numeric thresholds.
5. **Discovery / Metadata / OpenAPI Rules** — Contract-level rules (security schemes, deprecation flags, supported values).

### 4. Database Documentation Structure (`docs/database/`)
Read all SQL migrations, `init.sql`/seed scripts, and repository/DAO classes before writing.

For **each** table, create `docs/database/tables/<table_name>.md` containing:
1. **Table Name, Purpose, Migration(s), and Repository** — relative paths to source SQL and data-access files.
2. **Columns Table** (`Column | Type | Nullable | Default | Description`):
   - Always record the **exact database column type with explicit length/precision** when defined or relevant to the DB engine (e.g., `VARCHAR(128)`, `NVARCHAR(256)`, `CHAR(36)`, `DECIMAL(18,2)`).
   - For unbounded types like PostgreSQL `TEXT`, document `TEXT` accurately and call out any application-enforced length/format bounds in the Notes section.
3. **Constraints & Foreign Keys** — primary keys, unique constraints, check constraints, outbound FKs (with `ON DELETE`/`ON UPDATE` actions), and inbound references from other tables.
4. **Indexes** — index name, type (PK, Unique, B-tree, partial, etc.), columns/filter expression, and purpose.
5. **Functions & Procedures Involved** — any DB functions, triggers, or stored procedures (state explicitly if none exist), plus the repository queries/transactions operating on the table (e.g., atomic updates, `FOR UPDATE` locks).
6. **Seed Data & Notes** — default seed rows, soft-delete/status caveats, or discrepancies between DB constraints and application-layer validation.

### 5. Verify, Prune Stale Docs & Cross-Link
- Re-check every status code, error string, TTL, claim name, config key, column type/length, constraint, index, and FK against the files you read.
- **Prune stale documentation**:
  - Compare existing `docs/database/tables/*.md` against the **current effective schema** after applying all migrations in order (including `CREATE`, `ALTER TABLE ... ADD/ALTER/DROP/RENAME`, `DROP TABLE`, and changes to column types/lengths, nullability, defaults, constraints, indexes, or foreign keys).
  - Delete doc files for dropped/removed tables and remove them from `docs/database/README.md`, its Mermaid ER diagram, and any inbound-reference lists on other tables.
  - Remove or mark as deprecated/removed any deleted endpoints, services, or business rules in `docs/business-logic.md`.
- Add concise links to `docs/business-logic.md` and `docs/database/README.md` in `README.md`.
- Note any gaps or deprecated flows clearly.
