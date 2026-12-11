# Roadmap

## Milestone 0 — Repository and technical validation

- [x] Establish product scope and architecture.
- [ ] Inspect repository baseline and add app/tooling scaffold.
- [ ] Build a dependency and license matrix for candidate projects.
- [ ] Confirm VRM 1.0 import/export round-trip in a minimal browser prototype.

## Milestone 1 — Web viewer and avatar project

- [ ] React + TypeScript application shell.
- [ ] Three.js viewport with orbit/pan/zoom and lighting controls.
- [ ] Load local GLB and VRM files.
- [ ] Save/load a versioned Avatar Recipe JSON.
- [ ] Display skeleton and mesh diagnostics.

## Milestone 2 — Base body and skin

- [ ] Select or generate a licensed base humanoid body.
- [ ] Define canonical humanoid skeleton and body-region groups.
- [ ] Support body proportions through morph targets or validated presets.
- [ ] Add realistic PBR and anime MToon skin profiles.
- [ ] Add texture import, preview, and replacement.

## Milestone 3 — Hair

- [ ] Define hair asset manifest and attachment contract.
- [ ] Equip/unequip hair independently.
- [ ] Support color/material variants.
- [ ] Validate VRM spring-bone export.

## Milestone 4 — Clothing

- [ ] Define garment slots and compatibility metadata.
- [ ] Import skinned garment GLB assets.
- [ ] Equip/unequip without modifying the base body.
- [ ] Implement body-region occlusion.
- [ ] Add garment material and texture editing.
- [ ] Add fit diagnostics and corrective morph support.

## Milestone 5 — Export and asset library

- [ ] Export VRM 1.0 and GLB.
- [ ] Validate expressions, humanoid mapping, and spring bones.
- [ ] Curate and package MakeHuman/MPFB CC0 base bodies, morphs, skin assets, and clothes.
- [ ] Curate and package selected Poly Haven CC0 PBR materials and HDRIs.
- [ ] Build an asset importer for per-item licensed sources such as Sketchfab; preserve attribution.
- [ ] Review additional CC0 clothing, hair, shoe, and accessory sources per individual asset.
- [ ] Convert and normalize selected assets into compatible GLB/VRM wardrobe packs.
- [ ] Build searchable local asset library and reusable presets.
- [ ] Add provenance/license report to project and exported asset packs.

## Non-goals for the first release

- Full browser-based sculpting or garment pattern CAD.
- Universal automatic fitting for arbitrary body topology.
- Real-time high-quality cloth simulation on all devices.
- A public asset marketplace before licensing, moderation, and provenance are implemented.
