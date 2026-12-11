# Development Log

This is the chronological engineering journal. Record factual progress only; distinguish documentation, implementation, and verified behavior.

## 2026-12-11 — Dual-style architecture and asset curation foundation

### Scope
Formalize the single-application / dual-style product decision and define license-aware asset acquisition.

### Decisions
- One VRM Fashion Studio supports realistic and anime workflows.
- Shared editor and core contracts; style-specific body, face, skin, hair, clothing, and shoe assets.
- One character identity can contain independent realistic and anime variants.
- Only individually license-cleared assets may be bundled.

See [Architecture Decision Records](decisions/README.md) and [Dual-Style System](dual-style-system.md).

### Artifacts added or updated
- `docs/dual-style-system.md`
- `docs/architecture.md`
- `docs/roadmap.md`
- `docs/resource-catalog.md`
- `assets/catalog/asset-manifest.schema.json`
- `assets/catalog/avatar-recipe.schema.json`
- `examples/avatar-recipes/two-style-character.example.json`
- `assets/library/realistic/README.md`
- `assets/library/anime/README.md`
- `assets/library/shared/README.md`
- `tools/asset-pipeline/`

### Verification status
- GitHub branch comparison confirms the documentation/schema files are present on `feat/asset-acquisition-pipeline`.
- Asset-pipeline tests have been added but have not yet been run in this environment.
- No third-party binary asset packs have yet been downloaded, converted, rigged, or validated.
- No browser editor implementation has yet been verified.

### Next tasks
1. Establish the React + TypeScript + Three.js application scaffold.
2. Define runtime TypeScript types and validation from the Avatar Recipe and asset manifest schemas.
3. Implement project load/save and realistic/anime variant selection.
4. Add GLB/VRM import and viewport diagnostics.
5. Curate one legally redistributable body asset for each style and validate the end-to-end workflow.
