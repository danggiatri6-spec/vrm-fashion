# Development Log

## 2026-12-11 — Semantic editor control catalog

### Implementation
- Added standalone `@vrm-fashion/editor-model` package.
- Defined 49 stable semantic control IDs spanning face proportions, eyes, brows, nose, mouth, cheeks, jaw, ears, body proportions, upper body, torso, lower body, limbs, and details.
- Added shared control descriptors with normalized ranges, grouping, default values, and advanced-control metadata.
- Added style capability descriptors for realistic/PBR and anime/MToon while retaining the same semantic intent IDs.
- Added normalization helpers that reject non-finite direct values, clamp supported values, and drop unknown IDs from imported recipe snapshots.
- Added Vitest tests for control catalog size, unique IDs, cross-style semantic parity, clamping, invalid input, and unknown recipe keys.

### Important boundary
- The IDs are editor intent identifiers, not mesh morph-target names.
- Actual realistic and anime meshes must provide independent, validated morph mappings and supported ranges.
- This package does not claim that any control currently deforms a loaded model.
- The tests are authored but have not been executed; no dependency install or typecheck has been performed.

### Next tasks
1. Create the React + TypeScript application scaffold.
2. Build the Three.js viewport and local VRM/GLB loading path.
3. Render Face/Body controls from this catalog and connect them to the morph runtime.
4. Author and validate separate realistic/anime morph profiles against actual assets.

## 2026-12-11 — Morph runtime package and interaction tests

### Implementation
- Added a standalone `@vrm-fashion/morph-runtime` package manifest and strict TypeScript configuration.
- Added Vitest coverage for defaults, range clamping, missing/unknown targets, non-accumulating updates, expression morph isolation, reset, undo/redo, and cancelled gestures.
- Added gesture-based history: begin once, preview during drag, commit once on release; cancel restores the pre-drag snapshot.

### Verification status
- Test and typecheck scripts are configured.
- Tests have not been executed because this session has not installed dependencies or run a repository checkout.
- Browser/Three.js integration remains unverified; no face/body controls are connected to a UI yet.

### Next tasks
1. Run `npm install`, `npm test`, and `npm run typecheck` in a checkout.
2. Add a minimal React + Three.js app shell and avatar viewport.
3. Connect Face/Body sliders to the morph runtime and add keyboard/touch support.
4. Import test meshes with known morph targets and author separate realistic/anime profiles.

## 2026-12-11 — Initial morph runtime utility

### Implementation
- Added `packages/morph-runtime/src/index.ts` with a dependency-light morph-target adapter and immutable undo/redo snapshots.
- The adapter resets only profile-owned morph targets, applies profile defaults, clamps values to per-control ranges, and reports missing target names and unsupported controls.
- Added `packages/morph-runtime/README.md` describing the integration contract and limitations.

### Verification status
- Files are present on the development branch.
- TypeScript compilation, unit tests, Three.js integration, browser interaction, and VRM export have not yet been run.
- No morph-ready body asset or real profile-to-mesh mapping has been bundled yet.

### Next tasks
1. Add unit tests for defaults, clamping, missing targets, independent expression morphs, and undo/redo.
2. Add validated realistic and anime morph profiles tied to actual base-body meshes.
3. Build the React Face/Body controls and connect them to the runtime adapter.

## 2026-12-11 — Non-destructive face and body editing specification

### Scope
Add low-friction face sculpting and body-shape editing for both realistic and anime workflows.

### Decisions
- Face and Body editing are first-class workspaces in the same application.
- Use authored morph targets first; allow procedural deformation only through validated asset-specific adapters.
- Persist stable semantic control values and morph-profile versions per avatar variant.
- Keep source geometry unchanged; support live preview, reset, undo/redo, symmetry, and named presets.
- Realistic and anime variants share semantic control concepts but have separate mappings and safe ranges.
- Garment compatibility must be checked after body edits.

### Artifacts added or updated
- `docs/face-body-morph-system.md`
- `assets/catalog/morph-profile.schema.json`
- `assets/catalog/avatar-recipe.schema.json`
- `assets/catalog/asset-manifest.schema.json`
- `docs/architecture.md`
- `docs/roadmap.md`

### Verification status
- GitHub Contents API confirms the documentation and schema commits were written to `feat/asset-acquisition-pipeline`.
- No browser runtime, slider UI, morph-ready bundled body asset, or VRM export validation has been implemented or tested in this session.
- JSON schema syntax/validation tests have not yet been run.

### Next tasks
1. Establish the React + TypeScript + Three.js application scaffold.
2. Implement typed morph profile loading and validation.
3. Implement a Three.js morph-target adapter with undo/redo and reset.
4. Build shared Face and Body panels with style-specific control profiles.
5. Add morph-ready realistic and anime test fixtures and garment fit-range checks.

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

This is the chronological engineering journal. Record factual progress only; distinguish documentation, implementation, and verified behavior.


## 2026-12-11 — VFSkin v1 asset contract

### Implementation
- Added `docs/VFSKIN_FORMAT_V1.md` defining the style-aware skin package, texture conventions, UV/body profile compatibility, material behavior, license gates, and validation checklist.
- Added `assets/catalog/vfskin.schema.json` for machine-readable VFSkin manifests.
- Added `examples/skins/vfskin-anime-female.example/skin.json` as a deliberately non-publishable template with placeholder provenance and `HOLD_FOR_LICENSE_REVIEW`.

### Decisions
- A skin texture is not considered portable solely because its image dimensions match; exact UV/body profile compatibility or a validated surface-transfer map is required.
- Realistic PBR and anime MToon are separate material workflows. Style-specific skin variants remain separate unless cross-style behavior is tested.
- Non-commercial project intent does not waive NoDerivatives, no-redistribution, or provider-specific restrictions. Only exact, verified grants may pass the asset gate.

### Verification status
- Documentation and JSON schema/example added to the development branch.
- No binary skin pack has been downloaded or bundled in this change.
- Schema validation and mesh/UV rendering tests remain to be run in CI.

### Next tasks
1. Implement schema validation and VFSkin package scanner in the asset pipeline.
2. Add a canonical female base-body/UV profile and a neutral test texture with project-owned rights.
3. Build a Blender surface-transfer prototype and render seam-check test images.
