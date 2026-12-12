# Development Log

## 2026-12-11 — First React / Three.js web editor scaffold

### Implementation
- Added root npm workspaces for `apps/*` and `packages/*`, with unified dev, build, test, and typecheck commands.
- Added `apps/web` with React, TypeScript, and Vite.
- Added a Three.js viewport with responsive sizing, lighting, grid floor, and local VRM/GLB/glTF loading using GLTFLoader and the three-vrm loader plugin.
- Added shared realistic/anime style selection and Face/Body workspaces generated from the semantic editor control catalog.
- Added Skin, Hair, Clothing, Library, and Export navigation placeholders.
- Added a responsive desktop/mobile editor layout and implementation notes.

### Explicit limitations
- Face/Body sliders currently update semantic parameter state only. They do not deform the loaded model because validated asset-specific morph profiles are not yet available.
- Project persistence, undo/redo UI, orbit controls, animation playback, asset browser, clothing fitting, skin/hair editing, and VRM export are not implemented.
- No redistributable base avatar or wearable binary assets have been bundled yet.
- Dependencies are declared but have not been installed; build, typecheck, tests, and browser smoke tests have not been run.

### Next tasks
1. Add package exports and verify npm workspace installation.
2. Run install, typecheck, tests, and production build; fix all actual errors.
3. Add OrbitControls, model framing/reset, and VRM update loop.
4. Implement versioned Avatar Recipe import/export and local persistence.
5. Acquire and validate one redistributable morph-ready base body per style before connecting sliders to mesh deformations.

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

This is the chronological engineering journal. Record factual progress only; distinguish documentation, implementation, and verified behavior.


## 2026-12-11 — VFSkin curation and non-commercial license gate

### Implementation
- Added VFSkin v1 format specification, JSON Schema, and a deliberately held example manifest.
- Added a conservative license-status function to the asset scanner.
- Added CC-BY-NC-4.0 and CC-BY-NC-SA-4.0 metadata support, requiring explicit non-commercial project context, modification permission, redistribution permission, and attribution where applicable.
- Added tests for non-commercial context, NoDerivatives hold behavior, and CC-BY attribution.
- Linked the VFSkin specification and schema from the README.

### Verification status
- Changes are committed to `feat/asset-acquisition-pipeline` and included in draft PR #1.
- Tests were added but have not been executed in this session.
- No third-party binary skin assets were downloaded or bundled. The sample manifest remains a placeholder and is not publishable.

### Next tasks
1. Run the asset-pipeline unit tests in CI.
2. Add a skin-specific scanner command that validates VFSkin manifests and texture dimensions.
3. Build a canonical female base-body/UV profile and a neutral test texture with project-owned rights.
4. Build a Blender surface-transfer prototype and render seam-check test images.


## 2026-12-11 — VFSkin package validator

### Implementation
- Added `tools/asset-pipeline/vfskin_validate.py` with standard-library-only validation for VFSkin v1 packages.
- Checks manifest version and key identity fields, complete body coverage, unique texture roles/files, required face/body base-color maps, safe package-relative paths, texture existence, PNG signature/IHDR dimensions, and declared channel count.
- Evaluates every provenance record through the existing license gate. A license hold or explicit hold status keeps the package on hold.
- The validator cannot promote assets to `TECHNICALLY_VALIDATED` or `PUBLISHED`; those states remain human-review decisions.
- Added dedicated VFSkin validator tests for valid packages, path traversal, missing textures, dimension mismatch, unsupported WebP input, NoDerivatives holds, and placeholder provenance.
- Removed duplicate license-gate definitions and duplicate test methods from the original asset-pipeline module/tests.

### Verification status
- Validator and tests are committed to `feat/asset-acquisition-pipeline`.
- PNG validation currently checks signature and IHDR metadata; it does not fully decode pixel streams or verify CRCs.
- VFSkin validator v1 accepts PNG only. WebP support remains future work.
- GitHub Actions asset-pipeline run #12 passed on commit `b0bc3d96af5d296667fd586022811aaf522c33f2`: all 13 tests passed. The first run exposed a semantic issue where license-held packages still returned `valid: true`; the validator was corrected so license holds fail the automated gate.

### Next tasks
1. Verify the complete asset-pipeline test suite in GitHub Actions and fix any failures.
2. Add strict manifest validation for every VFSkin schema field.
3. Define the first project-owned female base-body and UV profile before attempting third-party texture transfer.


## 2026-12-11 — Strict VFSkin manifest gate

### Implementation
- Extended the VFSkin validator to reject unknown top-level and texture fields, invalid style/material/normal/atlas enums, malformed asset IDs, incomplete provenance, invalid source/license URLs, malformed SHA-256 strings, non-boolean permission flags, invalid texture dimensions, and malformed coverage arrays.
- Added regression tests for missing material workflow and invalid provenance hashes.

### Verification status
- The previous asset-pipeline CI run passed all 13 tests.
- The strict-manifest additions now bring the suite to 15 tests; CI for the latest commit is pending.


## 2026-12-11 — Complete canonical avatar foundation

### Decision
- Adopt a complete avatar resource set as the foundation of each supported style. UV profiles are selected from the actual canonical mesh, not designed independently and retrofitted to arbitrary VRM files.
- Realistic and anime may have separate canonical geometry, UVs, morph targets and wearable assets while sharing the same application/editor contracts.
- A VRM file is a candidate/import format, not proof of a complete reusable avatar resource set.

### Artifacts added
- `docs/CANONICAL_AVATAR_STANDARD_V1.md`: required geometry, UV, skin, rig, deformation, hair, clothing, material, export and provenance evidence; lifecycle states; acceptance criteria.
- `assets/catalog/canonical-avatar.schema.json`: machine-readable manifest contract.
- Updated architecture, roadmap and README links.

### Verification and limitations
- Documentation and schema were committed to `feat/asset-acquisition-pipeline`.
- No real canonical avatar has been selected, bundled or validated yet. No mesh counts, topology fingerprints, morph inventory or redistribution rights are claimed.
- The schema is a metadata contract; runtime package validation and actual asset validation remain to be implemented.

### Next tasks
1. Build a candidate evaluation matrix and inspect complete resource sets, not isolated meshes or skin textures.
2. Acquire and license-review the strongest realistic and anime candidates.
3. Implement a manifest validator and Blender-side mesh/UV/rig/morph inspection report.
4. Only then register concrete canonical body/UV profiles and connect face/body controls to real morph targets.


## 2026-12-11 — Avatar Recipe project persistence and interchange

### Implementation
- Added `@vrm-fashion/avatar-recipe` with a typed v1.0.0 recipe model, defensive parser, and style-separated morph-value extraction.
- Added tests for realistic/anime value isolation, unsupported schema versions, non-finite morph values, and duplicate variant IDs.
- Added editor controls for project naming, browser-local save, startup restoration, JSON import, and JSON export.
- Realistic and anime morph values now live in independent editor state maps and are serialized into sibling variants.
- Imported recipe metadata and morph values are retained; model binaries are not embedded or automatically fetched.

### Explicit limitations
- Browser storage is local to the current browser profile and device; JSON export is the portable backup.
- Recipe parser validates the fields consumed by the current editor, not every optional field in the full JSON Schema.
- Model asset references are preserved as identifiers, but this milestone does not resolve/download those assets.
- The sliders still do not deform the loaded mesh until compatible per-asset Morph Profiles are available.
- Tests have been authored but have not been run in this session; no typecheck, production build, or browser smoke test is claimed.

### Next tasks
1. Run CI and fix any actual TypeScript or test failures.
2. Expand recipe round-trip preservation to all schema fields, including equipped assets, material variants, expressions, poses, and export settings.
3. Add explicit recipe schema validation in CI.
4. Bind style-specific morph profiles to actual redistributable base meshes before enabling live deformation.


## 2026-12-11 — Canonical avatar candidate research

### Findings
- Shortlisted MakeHuman / MPFB2 CC0 asset data as the primary realistic candidate. Its documented asset set includes a stable basemesh, morph targets, rigs, textures, clothes, poses and expressions. MPFB source code is GPLv3 and must remain separately licensed from its CC0 asset data.
- Identified VRM Avatar Maker as a strong browser/VRM reference: its README describes complete realistic VRM/GLB output, while its generated ASSETS catalog enumerates individual CC0 body, hair, clothing and skin assets.
- Identified HumanForge as a secondary implementation reference with a documented CC0 MakeHuman/MPFB asset package.
- Initial anime search did not identify a complete candidate meeting our full geometry/UV/skin/rig/morph/hair/clothing/export gate. AniForge and a CC0 stylized rigged model remain references/components only, not canonical approvals.
- Excluded VRoid sample models A–Z from built-in canonical assets because the published terms prohibit using their data to develop a character-creation service.

### Artifacts
- Added docs/CANONICAL_AVATAR_CANDIDATES.md with candidate matrix, evidence links, license boundaries, rejection rationale and required validation steps.
- Updated roadmap and README.

### Verification status
- Findings are based on public project documentation and license terms; no candidate binary package has yet been downloaded or inspected in Blender.
- MPFB2/MakeHuman is a primary candidate, not yet an approved canonical avatar. Anime remains unselected.


## 2026-12-11 — Canonical avatar source-package audit tooling

### Implementation
- Added `tools/asset-pipeline/audit_avatar_package.py` to inventory a lawfully acquired avatar source directory.
- The report records per-file SHA-256, byte size, extension/category counts, and limited evidence hints for geometry, textures, MakeHuman target/rig files, wearable descriptors, and license-document names.
- Added package file-count/size limits and symlink rejection.
- Added three tests covering inventory/hash output, symlink rejection, and empty-package handling. The audit status is deliberately fixed to `INCOMPLETE_REQUIRES_MANUAL_REVIEW`; filenames and extensions cannot prove topology, UVs, rigging, morph compatibility, or license scope.
- The existing asset-pipeline GitHub Actions test discovery automatically includes the new `test_audit_avatar_package.py` suite.

### Verification and limitations
- The new files were committed to `feat/asset-acquisition-pipeline`.
- No MPFB2/MakeHuman binary source pack has been downloaded or inspected in this session. No mesh counts, UV validation, morph inventory, rig validation, or asset redistribution approval is claimed.
- The next technical step is to acquire the source package from its official provider, run this inventory, then build a Blender inspection adapter for actual mesh/UV/armature/morph evidence.


## 2026-12-11 — CI diagnosis and source corrections

- Inspected the failed Web and package CI job logs rather than treating a queued run as successful.
- Fixed literal escaped newline sequences in the web editor's local recipe restoration helper. Verified the affected source range now contains normal TypeScript lines.
- Fixed the Avatar Recipe test import to use the explicit `.js` extension required by the repository's NodeNext TypeScript configuration.
- The preceding CI run confirmed the web app, editor-model, and morph-runtime typechecks passed; it then failed on the Avatar Recipe test import path.
- Asset Pipeline unit-test workflow run #38 completed successfully.
- Web and package CI run #87 is the current validation for these corrections; its final result has not yet been confirmed. Do not treat the build as green until all steps complete.


## 2026-12-11 — Blender avatar technical evidence inspector

### Implementation
- Added `tools/asset-pipeline/inspect_avatar_blender.py`, designed to run inside Blender's bundled Python.
- Supports source scene loading for `.blend`, `.glb`, `.gltf`, `.fbx`, and `.obj`.
- Inventories mesh/edge/polygon/triangle counts, index-connectivity topology fingerprints, UV layer names and coordinate bounds, shape-key names/ranges, vertex groups and weight coverage counts, material image-node references, and armature bone hierarchies.
- Added pure-Python tests for topology fingerprint stability under polygon rotation/winding and sensitivity to connectivity changes.
- Documented the command and evidence limitations in the asset-pipeline README.
- Fixed JSON report newline output in the source-package inventory tool.

### Verification and limitations
- Pure helper tests are included in the existing asset-pipeline unittest discovery.
- Blender is not installed in the GitHub Actions job; no real Blender import/smoke test has yet been run.
- The inspector reports technical evidence only. It cannot certify semantic UV coverage, deformation quality, PBR correctness, licensing, or redistribution rights.
- No MakeHuman/MPFB2 binary source package has been downloaded or inspected; no canonical avatar is approved.

## 2026-12-11 — Morph profile contract validation

### Implementation
- Added `validateMorphProfile` to reject malformed or unsafe-to-apply morph profile definitions before runtime use.
- Checks supported schema version/style, non-empty profile identity, unique semantic control IDs, finite ordered ranges, in-range defaults, non-empty mappings, unique target ownership, and finite weight transforms.
- Added positive and negative unit tests for valid profiles, duplicate controls/targets, invalid ranges/defaults, and unsupported schema versions.
- Clarified that schema validation does not replace asset-to-mesh topology and skeleton compatibility checks.

### Verification status
- Tests are authored but not yet executed in a local checkout. CI is the verification source of truth.


## 2026-12-11 — Blender inspector reliability and rig evidence

### Implementation
- Repaired malformed literal newline sequences in the Blender inspector source that prevented Python parsing.
- Added a streaming SHA-256 helper for the exact inspected source file.
- Expanded mesh evidence with zero-area geometry-face counts, UV layer counts, shared mesh datablock user counts, Armature modifier targets, and non-armature modifier inventory.
- Added explicit errors when the required glTF, FBX, or OBJ importer operator is unavailable in the installed Blender build.
- Kept the report status at `TECHNICAL_EVIDENCE_COLLECTED_REQUIRES_REVIEW`; the inspector still cannot approve canonical avatars or infer licensing.

### Verification status
- Added a unit test for source-file SHA-256 alongside the topology and bounds helper tests.
- GitHub Actions status for this new commit has not yet been confirmed.
- Blender itself is not installed in the CI job; no real DCC import smoke test or MakeHuman asset inspection is claimed.

### Next tasks
1. Confirm the latest asset-pipeline CI run and inspect its job logs if it fails.
2. Run a real Blender smoke test against a lawfully acquired MakeHuman/MPFB2 source package.
3. Record component-level license evidence before admitting any source asset into the bundled template catalog.


## 2026-12-11 — Official MPFB2 asset-pack acquisition plan

### Research findings
- Confirmed from official MPFB2 documentation that MPFB2 2.0.8+ is installed as a Blender extension and uses separately downloaded asset packs; MPFB2 requires Blender 4.2+.
- Confirmed the upstream license split: MPFB2 code is GPLv3 while bundled graphical assets are CC0 1.0. The declared asset scope includes base mesh/proxies, targets/modifiers, textures, MHCLO clothing, rigs, poses, expressions and mesh-related JSON.
- Confirmed the official asset-pack index distinguishes CC0 and CC-BY categories. The initial intake plan prioritizes MakeHuman system assets, CC0 skin packs, CC0 realistic deformation targets, hair, clothing and pose packs; CC-BY packs remain separate and require attribution.
- Updated `docs/resource-catalog.md` and `docs/CANONICAL_AVATAR_CANDIDATES.md` with exact official references and a prioritized acquisition matrix.

### Verification and acquisition status
- This is a source/license research result only. No asset archive has been downloaded, hashed, unpacked, or inspected in this turn.
- MPFB2/MakeHuman remains the primary realistic candidate, not an approved canonical avatar.
- No anime canonical candidate has yet met the complete-avatar package gate.


### License inventory correction
- A second pass through the official asset-pack index showed that CC-BY is broader than animal/furry targets and eye materials: it also includes several clothing, hair, footwear and accessory packs (for example Hair 02/03, Dress 02/03, Pants 02/03, Shirts 02/03, Shoes 02/03, and selected hats/jewelry/masks).
- Corrected the resource catalog and canonical-candidate notes so the CC0-only pack does not accidentally absorb those CC-BY items.


## 2026-12-11 — Anime base-mesh candidate review

- Reviewed AniForge's public README and base-mesh specification. It documents ten CC0 rigged starter characters (five KayKit Adventurers and five Quaternius humanoids) and a useful Blender 4.2+ NPR/procedural workflow.
- The existing imported-base route is limited to height and material/lighting changes; it does not currently provide body-ratio editing or independently swappable hair/clothing. Blink/Smile/Mouth_Open keys are heuristic additions, not a complete morph library.
- Added AniForge as a technical reference and possible source of CC0 anime starting assets, but explicitly rejected it as an already-complete canonical avatar package.
- No AniForge/KayKit/Quaternius binary assets were downloaded or inspected. Any chosen base still requires file-level license verification, Blender audit, morph authoring, wearable separation, and VRM export validation.


### Direct archive source recorded
- Located the official MakeHuman system asset ZIP URL; the upstream page reports approximately 267 MB and itemizes the CC0 contents.
- Added the exact archive URL and a hash-before-extract requirement to the resource catalog.
- Download attempt from this environment failed because the external asset host could not be resolved. No binary, SHA-256, or Blender audit is claimed; the source URL is ready for a local acquisition step.


## 2026-12-11 — MHCLO fitting-map parser

### Implementation
- Added `tools/asset-pipeline/mhclo_parser.py` to parse MakeHuman/MPFB MHCLO metadata, OBJ/MHMAT/MHW references, exact and barycentric vertex mappings, delete-vertex indices, tags, scale references and source SHA-256.
- Converted MakeHuman Y-up/Z-depth fitting offsets to Blender Z-up coordinates using the upstream documented mapping `(x, -z, y)`.
- Added path containment, absolute-path, symlink, file-size, vertex-count and delete-range safety checks.
- License parsing uses an anchored declaration instead of MPFB's documented loose substring heuristic. An embedded license remains unverified and cannot pass the publication gate.
- Added parser tests for exact/weighted maps, offsets, deletion ranges, missing/unknown license, false-positive license text, traversal, Windows absolute paths, symlinks, malformed mappings and missing OBJ declarations.
- Documented the command and limitations in the asset-pipeline README.

### Verification status
- The new Python tests are committed but a fresh Asset pipeline CI result has not yet been confirmed.
- No actual upstream MHCLO/OBJ package has been downloaded or used for a real-world compatibility smoke test.

- Follow-up hardening preserves legacy free-form license/copyright comments for human review without auto-classifying them, rejects a symlinked MHCLO source, ignores fields beyond the documented nine-value weighted mapping, caps delete-range expansion, and treats the MHW filename field as an informational hint per MPFB's format reference.
- Added regression tests for legacy license comments, MHW hint semantics, ignored extra mapping fields, and symlinked source files.


## 2026-12-11 — Ensure Python asset tests run on feature pushes

- The standalone asset-pipeline workflow's push trigger was restricted to `main`, while feature branch commits were only running the web workflow. To make the new MHCLO tests verifiable before merge, added Python 3.12 setup and `unittest discover` to `.github/workflows/web-ci.yml`.
- Also expanded the standalone asset-pipeline workflow's push branch filter to include `feat/asset-acquisition-pipeline`.
- The new Web/package CI run is queued/in progress; do not count the MHCLO tests as passing until its test step completes successfully.


## 2026-12-11 — Unified body mesh and wardrobe compatibility decision

### Decision
- Accepted one canonical full-body topology, vertex order, UV profile and armature/weight-index contract for both realistic and anime styles.
- Style differences are expressed through style-specific morph profiles, skin artwork/materials, face styling, hair, and validated garment variants rather than independent body topology families.
- Garments must target the canonical body profile and declare supported morph ranges; cross-style sharing requires fit/deformation validation.
- External VRM/GLB files are import candidates only until topology, UV, rig and morph compatibility are measured.

### Documentation
- Added `docs/unified-body-mesh-standard.md`.
- Updated canonical avatar, dual-style, architecture, roadmap and ADR documentation.

### Verification status
- This is an accepted architecture contract, not a claim that the canonical mesh has already been acquired or selected.
- No real topology fingerprint, vertex count, UV hash, garment fit test or cross-style deformation result is claimed yet.
- Next gate is to evaluate candidate meshes and prove realistic/anime silhouettes plus one test garment on the same topology before freezing the profile.


## 2026-12-11 — MHM character recipe parser

### Implementation
- Added `tools/asset-pipeline/mhm_parser.py` for MakeHuman character recipe files.
- Parses version/name, body modifiers, body-part and clothing references with UUIDs, skeleton, skin material, clothes-hide-faces/subdivision flags, and camera values.
- Preserves unknown directives for forward compatibility and rejects symlinked source files, unsafe skeleton/material paths, malformed booleans, malformed modifiers, and non-finite numeric values.
- Explicitly distinguishes an MHM recipe from a self-contained avatar: external asset references must be resolved and audited separately.
- Added nine focused parser tests and documented the CLI in the asset-pipeline README.

### Verification status
- The Python test suite is now included in Web/package CI on feature-branch pushes. The current CI run is being checked; no MHM parser test result is claimed until that run completes.
- No real upstream MHM preset has yet been parsed against a downloaded MPFB asset library.


### Verification update — 2026-12-11
- Asset pipeline workflow run #47 passed on commit `4a7d0c2519ad2d5aaa3f9e589e10f71c1bc4b515`: **43 tests passed**, including the new MHCLO and MHM parser suites.
- Web/package CI run #144 also completed successfully for that commit.
- The latest development-log-only commit is newer than those code-tested commits; no code changes were made after the tested parser versions.


## 2026-12-11 — Same-mesh realistic-to-anime conversion

### Product and architecture decision
- Added a first-class conversion path that preserves the exact canonical body/head mesh, UV coordinates, vertex order, topology, humanoid rig and skin weights when the target anime style fits the validated morph range.
- Defined three conversion levels: material-only stylization, same-topology morph conversion (primary target), and component replacement for designs that exceed same-mesh limits.
- Realistic and anime variants remain siblings under one character identity; the realistic source mesh and texture are never destructively overwritten.

### Skin conversion specification
- Defined UV-preserving conversion from realistic BaseColor to anime BaseColor, with color-space normalization, baked-light/detail reduction, semantic region masks, palette simplification, blush/detail overlays, seam correction and human review.
- Explicitly keeps normal/roughness/AO maps out of BaseColor color quantization; MToon shadow/rim/outline controls remain material parameters.
- Documents limitations: arbitrary baked illumination cannot be perfectly removed, UV layouts are avatar-specific, and derivative redistribution depends on the source license.

### Artifacts
- Added docs/realistic-to-anime-style-conversion.md.
- Added assets/catalog/style-conversion-profile.schema.json.
- Updated Canonical Avatar Standard, architecture, dual-style system, roadmap and README.

### Verification status
- Specification and schema are committed. No skin texture conversion code, browser UI, canonical body asset, real same-mesh validation or AI texture generation is claimed yet.
- Schema syntax and CI checks must be confirmed by the feature-branch workflows.

### Verification update
- Asset pipeline CI run #49 passed on commit d59cda3089cc434ed3c3a8e22d8f7a39a020e99f: **48 tests passed**, including five new style-conversion schema contract tests.
- Web/package CI run #164 has completed the Python asset-test step successfully; dependency installation and TypeScript/build stages are still running at the time of this entry.


## 2026-12-11 — Deterministic anime skin stylizer MVP

### Implementation
- Added `tools/asset-pipeline/skin_style_converter.py`: non-destructive PNG stylization using Gaussian smoothing, RGB posterization and controlled saturation/contrast.
- Supports optional same-resolution grayscale masks, preserves source alpha and output dimensions, hashes source/output, and writes a conversion sidecar with algorithm/version, parameters, source classification and license provenance.
- Refuses to overwrite source or existing output files. BAKED_LIGHTING inputs require explicit opt-in; UNKNOWN inputs produce a warning.
- All outputs remain `GENERATED_REQUIRES_REVIEW`; derivative redistribution is never approved automatically.
- Added nine unit tests and installed Pillow in the asset-pipeline CI workflow.
- Documented CLI usage and the MVP's limitations in the asset pipeline README and style conversion specification.

### Verification boundaries
- This is a deterministic image stylizer, not albedo reconstruction, semantic skin segmentation, seam repair, AI inpainting, MToon generation or a 3D preview.
- No real avatar texture has been converted in this session; tests use synthetic PNG fixtures. A real UV atlas and its corresponding mesh are still required for visual validation.

### CI and refinement update
- Asset pipeline CI run #55 passed on commit 48820b7a78a05fae1d447de2f912a43e3ab68feb: **58 tests passed**.
- Added an exact tonal-level quantizer and moved quantization after saturation/contrast adjustments so the requested palette size is retained.
- Web/package CI run #176 passed its Python asset tests, dependency installation, TypeScript typecheck, application unit tests and production build; the workflow was completing its cleanup steps at the time of this entry.
- The preceding run exposed a test assertion that correctly caught post-quantization contrast altering palette values; processing order was corrected before the passing run.

## 2026-12-11 — UV semantic region mask foundation

### Implementation
- Added UV Region Mask Set v1 schema, documentation and a Pillow-based package validator.
- Each mask set is bound to a specific body profile/version, UV profile/version and exact texture resolution; v1 defines face, neck, torso, arms, hands, legs and feet regions.
- Validator checks safe relative paths and symlinks, PNG decoding, 8-bit grayscale mode, dimensions, non-empty masks, SHA-256, required region coverage and configurable non-zero pixel overlap.
- Structural success is only READY_FOR_HUMAN_REVIEW. The validator never grants semantic approval; anatomical mask placement still requires review against the matching mesh and UV layout.
- Added synthetic tests for valid packages, hash/dimension/channel mismatch, overlap, missing regions, traversal and empty masks.

### Verification boundaries
- No canonical avatar or real UV layout has been approved, so no production mask images are bundled or claimed as anatomically correct.
- The validator does not generate masks, extract UV islands, inspect mesh anatomy, repair seams or test morph extremes.
- License metadata is recorded as evidence, not treated as legal approval.

### UV mask validator hardening
- Added defensive type checks for malformed enum/region/path values so untrusted JSON produces validation errors instead of uncaught type errors.
- Capped each decoded mask at 16,777,216 pixels (4096 × 4096) to bound image and overlap-check memory use.
- Added a regression test for unhashable JSON values; the full suite is being re-run by GitHub Actions.

### UV mask composition utility
- Added uv_mask_compose.py to validate a mask package and combine selected semantic regions using per-pixel maximum blending.
- The compositor records selected region IDs and source hashes, body/UV profile identity, output hash and conservative review/license state in a sidecar.
- Added synthetic tests for composition, missing regions, overwrite protection and invalid source packages.
- Its output can be passed to skin_style_converter.py as the existing grayscale --mask input for region-targeted stylization.

### UV mask and compositor CI verification
- Asset pipeline CI run #64 passed.
- Web/package CI run #191 passed all stages: Python asset tests, dependency installation, TypeScript typecheck, application unit tests and production build.
- The Python suite reported 71 tests passed. Its log exposed a Pillow deprecation warning in one test assertion; the assertion was updated to use raw image bytes, and a fresh CI run is pending.

## 2026-12-11 — Browser UV skin texture preview

### Implementation
- Added `apps/web/src/SkinTextureEditor.tsx` and connected it to the Skin workspace.
- Users can load a local BaseColor image and one grayscale PNG mask for each of seven semantic regions (face, neck, torso, arms, hands, legs, feet), switch regions, toggle the overlay, adjust overlay opacity and export a diagnostic PNG preview.
- The preview checks mask dimensions against the BaseColor dimensions and refuses to overlay mismatched images. Browser processing stays local; no texture is uploaded.
- The Skin workspace now uses the central editor area; the left panel explains the workflow.

### Explicit limitations
- This is a 2D image-space overlay and masked stylization preview only. It does not project UV masks onto the imported VRM mesh, verify anatomical meaning, inspect UV islands/seams, or create editable skin layers.
- The exported PNG contains the colored diagnostic overlay and must not be used as a production skin texture.
- No canonical Avatar or production UV mask package is bundled yet.

### Verification
- Web/package CI #200 passed after the UI change: Python asset tests, dependency installation, TypeScript typecheck, application unit tests and production build all succeeded.


## 2026-12-11 — Browser masked anime skin stylization

### Implementation
- Added `packages/skin-system`, a dependency-free TypeScript pixel-processing core with unit tests for mask weighting, partial influence, alpha preservation, immutable inputs and invalid buffer/options.
- Added local browser controls for tonal levels, saturation, contrast and optional smoothing. Stylization is applied only within the active region mask; mask grayscale values blend proportionally.
- The original BaseColor file remains unchanged. Purple mask visualization is a separate optional diagnostic overlay.
- Root `npm run typecheck` and `npm test` now include the new skin-system workspace.

### Limits
- This is a deterministic posterization/stylization effect, not AI reconstruction, albedo extraction, seam repair, anatomy detection or production MToon authoring.
- Exported preview PNG may include the purple overlay and is not a production skin texture.
- Web CI is required to confirm the new workspace scripts and browser integration.

### Skin-system package and browser preview refinement
- Extracted the mask-weighted pixel stylizer into `packages/skin-system`; it validates inputs, preserves source alpha, does not mutate input buffers and is covered by four Vitest cases.
- Root `npm run typecheck` and `npm test` now include the skin-system workspace.
- The browser preview downsamples large source textures to a maximum 2048-pixel longest edge for bounded preview memory while requiring each mask's original dimensions to match the source texture.
- The UI rejects masks that decode as colored or non-opaque pixels; the asset package validator remains the authoritative 8-bit grayscale PNG check.
- Web/package CI #221 passed all stages after the package integration and preview downsampling. CI #222 passed all stages, including the final grayscale-input guard.


## 2026-12-11 — Non-destructive skin overlay stack foundation

### Implementation
- Added `assets/catalog/skin-overlay-stack.schema.json` for versioned, independently addressable skin detail layers.
- Added `packages/skin-system/src/overlay-stack.ts` with validation for body/UV profile binding, resolution, sRGB, stable layer IDs, safe relative paths, SHA-256 declarations, optional mask provenance, opacity, blend mode, unique order, explicit license rights and review status.
- Added deterministic layer ordering and active-layer selection (enabled with opacity above zero).
- Added four unit tests for ordering, disabled layers, duplicate IDs/order, path traversal, mask hash requirements, opacity and license-right declarations.
- Documented that metadata validation does not decode textures, verify file hashes/dimensions, render blend modes or certify anatomical placement.

### Verification status
- Implementation and tests are committed to the feature branch. GitHub Actions must complete before the new tests are considered passing.
- No browser layer-stack UI, image compositing engine or real-avatar UV overlay validation is claimed.

## 2026-12-12 — RGBA skin overlay compositor foundation

### Implementation
- Added `packages/skin-system/src/compositor.ts` for non-destructive straight-alpha RGBA compositing.
- Supports normal, multiply, screen and add blend modes, per-layer opacity, source alpha and optional opaque grayscale masks.
- Applies overlays in supplied order and returns new buffers; BaseColor and layer inputs are not mutated.
- Added six compositor test cases covering blend modes, partial/zero masks, disabled layers, transparent destinations, ordering, invalid buffers/opacity and mask format.
- Explicitly documented that current blend math operates on 8-bit sRGB values, not linear-light color space.

### Verification status
- GitHub Actions was triggered for the compositor and mask-validation changes; the newest run is queued/in progress at the time of this entry.
- This is a pixel-processing core only. Browser layer controls, image decoding/resampling, file hash verification, saved layer-stack integration and real-avatar UV validation remain pending.
