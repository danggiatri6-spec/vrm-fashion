# Development Documentation Workflow

## Purpose

Keep product intent, technical decisions, implementation details, and verification status in the repository as work proceeds. Chat discussion is not the sole source of truth.

## Documentation layers

| Layer | Location | What belongs here |
|---|---|---|
| Product scope | `README.md`, `docs/product-requirements.md` | Product promise, users, workflows, release boundaries |
| Architecture | `docs/architecture.md`, `docs/dual-style-system.md` | Modules, responsibilities, interfaces, data flow |
| Decisions | `docs/decisions/README.md` | Accepted/rejected decisions, rationale, consequences |
| Asset library | `docs/resource-catalog.md`, `assets/catalog/` | Sources, licenses, manifests, pack status |
| Delivery plan | `docs/roadmap.md` | Milestones, priorities, acceptance criteria |
| Development journal | `docs/development-log.md` | Dated progress, files changed, tests, blockers, next actions |

## Update rules

1. **Capture decisions immediately.** When a product or architecture decision is made in conversation, add or update the relevant document in the same work session.
2. **Record rationale, not only conclusions.** Explain why the decision was made and what it changes.
3. **Use explicit status labels.** Distinguish `Proposed`, `Accepted`, `Implemented`, `Verified`, `Blocked`, and `Superseded`.
4. **Never claim unverified work.** A file written is not a feature implemented; a test added is not a test passed; a source registered is not an asset bundled.
5. **Link artifacts.** Reference the exact code, schema, asset pack, PR, or test path.
6. **Keep one source of truth.** Put detailed requirements in their owning document and link to them from README/roadmap rather than copying conflicting versions.
7. **Update after implementation.** Record changed paths, commands/tests actually run, results, known gaps, and next step.
8. **Preserve history.** Append decision records and dated journal entries. When a decision changes, mark the old one superseded instead of silently deleting it.

## Required development-session closeout

Every substantial development session should update `docs/development-log.md` with:
- Date and scope
- Decisions made or changed
- Files and modules changed
- Tests/validation run and exact outcome
- Remaining risks and blockers
- Next concrete task

## Status definitions

- **Proposed:** under discussion; not a binding implementation requirement.
- **Accepted:** product/architecture decision approved for implementation.
- **Implemented:** code or documents have been added.
- **Verified:** relevant tests or manual checks have actually passed.
- **Blocked:** work cannot proceed until a dependency or decision is resolved.
- **Superseded:** replaced by a later decision; retained for history.
