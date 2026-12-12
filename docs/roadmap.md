# Roadmap

## Milestone 0 — Repository and technical validation

- [x] Establish product scope and architecture.
- [x] Define one application with realistic and anime creation styles.
- [x] Define shared contracts versus style-specific asset profiles.
- [ ] Inspect repository baseline and add app/tooling scaffold.
- [ ] Build a dependency and license matrix for candidate projects.
- [ ] Confirm VRM 1.0 import/export round-trip in a minimal browser prototype.

## Milestone 1 — Shared web editor and avatar project

- [x] React + TypeScript + Vite application shell.
- [ ] Shared workspace navigation for Body, Face, Skin, Hair, Clothing, Accessories, Library, and Export.
- [ ] Style selector for Realistic and Anime; render controls from style capabilities.
- [x] Three.js viewport with orbit rotation/zoom and basic lighting controls.
- [x] Load local VRM and GLB files into the Three.js viewport.
- [x] Save/load a versioned Avatar Recipe with character identity and independent style variants (local save/restore and JSON import/export; asset resolution remains pending).
- [x] Define stable semantic Face and Body control IDs shared by both styles.
- [x] Add normalized value validation and control grouping for editor panels.
- [ ] Add style-specific morph profile mappings validated against real meshes.
- [ ] Add Face and Body workspaces with grouped sliders, numeric entry, and symmetry lock.
- [ ] Connect non-destructive morph application, reset, undo/redo, and before/after comparison to UI.
- [x] Persist per-control values in each avatar variant; morph profile ID/version binding remains pending.

## Milestone 2 — Complete canonical avatar foundations

- [x] Establish the complete-resource-set-first decision and canonical avatar package contract.
- [x] Add canonical avatar manifest schema and validation-state vocabulary.
- [x] Research and shortlist complete realistic avatar foundations; MPFB2/MakeHuman CC0 asset system is the primary candidate pending binary validation.
- [ ] Acquire and validate the MPFB2/MakeHuman CC0 asset set and test VRM/GLB export.
- [ ] Audit the VRM Avatar Maker and HumanForge asset pipelines as implementation references.
- [x] Initial anime candidate search: no complete package yet meets the canonical gate; VRoid sample models are excluded because their terms prohibit use in a character-creation service.
- [ ] Continue searching for a complete, redistributable anime avatar package or author a project-owned full package from individually cleared components.
- [ ] Select one canonical body topology/UV/rig foundation shared by both styles after geometry, skin, morph, garment-fit, export and redistribution checks.
- [ ] Prove realistic and anime silhouettes can both be achieved on the same canonical topology before freezing the body profile.
- [x] Specify same-mesh realistic-to-anime conversion levels and non-destructive variant behavior.
- [x] Specify UV-preserving anime skin texture conversion, color-space rules, seam review and derivative-license gates.
- [ ] Implement same-mesh compatibility checks for topology, UV coordinates, vertex order, rig and skin weights.
- [x] Implement deterministic non-destructive PNG skin stylization MVP with source/output hashes, optional mask, alpha preservation and provenance sidecar.
- [x] Add local 2D BaseColor + per-region grayscale UV mask overlay preview with dimension checks and preview export.
- [x] Add browser-side mask-weighted anime skin stylization preview with non-destructive pixel core and unit tests.\n- [x] Define a versioned non-destructive skin overlay stack and metadata validator (image compositing and UI controls remain pending).
- [ ] Add UV-aware 3D projection, mesh-verified semantic masks, seam inspection/repair and improved albedo handling; the current 2D viewer and image stylizer are not a complete skin conversion pipeline.
- [ ] Validate anime morph ranges on an acquired canonical body; keep extreme topology-changing archetypes on a separate component/profile path.
- [ ] Compute real mesh topology fingerprints and record exact vertex/triangle counts from acquired assets.
- [ ] Define canonical semantic humanoid skeleton contract.
- [ ] Define style-specific body profiles, face controls, morph targets, and body-region groups.
- [ ] Support body proportions through morph targets or validated presets.
- [ ] Define semantic face-control catalog with separate realistic/anime mappings.
- [ ] Validate morph profile compatibility against mesh topology and body profile.
- [ ] Add named face/body presets and user-saveable presets.
- [ ] Add realistic PBR and anime MToon skin profiles.
- [ ] Add texture import, preview, and replacement for both styles.

## Milestone 3 — Hair and expressions

- [ ] Define style-aware hair asset manifest and attachment contract.
- [ ] Equip/unequip hair independently in both styles.
- [ ] Support color/material variants and style-specific geometry.
- [ ] Define shared expression intent mapped to style-specific morph targets.
- [ ] Validate VRM spring-bone export.

## Milestone 4 — Clothing and accessories

- [ ] Define shared garment slots and style/body compatibility metadata.
- [ ] Author garments against the one canonical body topology and armature; add style variants only when fit or visual design requires them.
- [ ] Validate garment morph/corrective support across realistic and anime body-shape envelopes.
- [ ] Equip/unequip without modifying the base body.
- [ ] Implement body-region occlusion.
- [ ] Add garment material and texture editing for PBR and MToon workflows.
- [ ] Add fit diagnostics and corrective morph support.
- [ ] Warn when edited body proportions exceed garment compatibility ranges.
- [ ] Support rigid and skinned accessories with attachment metadata.

## Milestone 5 — Export and curated asset library

- [ ] Export VRM 1.0 and GLB for both styles.
- [ ] Validate expressions, humanoid mapping, materials, and spring bones.
- [ ] Curate and package MakeHuman/MPFB CC0 realistic base bodies, morphs, skin assets, and clothes.
- [ ] Curate dedicated anime base bodies, faces, hair, skins, and garments from sources whose licenses permit redistribution.
- [ ] Curate selected Poly Haven CC0 PBR materials and HDRIs for realistic previews.
- [ ] Build an asset importer for per-item licensed sources such as Sketchfab; preserve attribution.
- [ ] Review additional CC0 clothing, hair, shoe, and accessory sources per individual asset.
- [ ] Convert and normalize selected assets into compatible GLB/VRM wardrobe packs.
- [ ] Build searchable local asset library with style/license/type filters and reusable presets.
- [ ] Add provenance/license report to project and exported asset packs.

## Cross-style variant milestone

- [ ] Allow one character identity to own realistic and anime sibling variants.
- [ ] Share descriptive metadata and design palette where appropriate.
- [ ] Keep geometry, UVs, textures, morph targets, and fitted garments independently addressable.
- [ ] Provide explicit conversion/derivative workflow; never silently convert by swapping materials.

## Documentation maintenance

- [x] Establish continuous documentation workflow.
- [x] Create architecture decision record log.
- [x] Start chronological development journal.
- [x] Specify non-destructive face/body morph architecture and schema.
- [x] Define semantic editor control catalog and value normalization package.
- [ ] Update the journal after every substantial implementation or validation session.
- [ ] Keep roadmap status synchronized with verified implementation.

## Non-goals for the first release

- Full browser-based sculpting or garment pattern CAD.
- Universal automatic fitting for arbitrary body topology.
- Real-time high-quality cloth simulation on all devices.
- Automatic lossless conversion between realistic and anime geometry.
- A public asset marketplace before licensing, moderation, and provenance are implemented.

## Face and body editing specification

See [Non-Destructive Face and Body Morph System](face-body-morph-system.md) and [editor-model package](../packages/editor-model/README.md). Semantic controls and normalization are implemented as a standalone TypeScript package; browser controls and real mesh mappings remain unimplemented.

## Skin overlay implementation status

- [x] Define versioned non-destructive skin overlay stack manifest.
- [x] Validate layer metadata, file paths, hash declarations, blend modes, ordering, rights and review state.
- [x] Implement RGBA compositor core with normal, multiply, screen and add blend modes, layer opacity and grayscale masks.
- [ ] Build browser UI to add/remove/reorder layers and edit opacity, visibility and blend mode.
- [ ] Decode and dimension-check imported overlay and mask images against the exact BaseColor resolution.
- [ ] Persist and reload overlay stacks in Avatar Recipe/project files.
- [ ] Validate overlay appearance on a real canonical Avatar UV and inspect seams in 3D.
