# Realistic ↔ Anime Style Conversion v1

## 1. Product decision

VRM Fashion must support a **same-mesh style conversion path**: a user can take a compatible realistic avatar body and create an anime-styled variant without replacing its canonical body mesh, UV coordinates, vertex order, face connectivity, humanoid rig, skin weights, or attachment coordinates.

This is a first-class workflow, not a promise that every realistic human can become every anime archetype without limits.

The conversion is layered and non-destructive:
1. Keep source avatar and source texture files unchanged.
2. Create an anime style variant that references the same canonical body mesh and UV profile.
3. Generate an anime skin texture set in the exact same UV layout.
4. Switch material workflow from glTF PBR to VRM MToon.
5. Apply only validated, topology-preserving anime morph targets to the shared body/head mesh.
6. Add style-specific eye, hair, clothing, and accessory components where original geometry cannot reasonably express the desired silhouette.

A user can return to the realistic variant without baking anime changes into the source.

## 2. Three conversion levels

### Level A — Material-only stylization
- Same mesh, UV, rig and weights.
- Replace/derive BaseColor and material parameters.
- Use MToon shading, controlled shadow bands, rim lighting and reduced specular response.
- Produces a stylized or cel-shaded human, not necessarily a convincing anime character.

### Level B — Same-topology anime conversion (primary target)
- Retain exact canonical vertex count/order, face connectivity, UV coordinates, rig and skin weights.
- Apply compatible morph targets for face proportions, head silhouette and body proportions.
- Create anime skin maps in the same UV space.
- Use separate eye surface/materials or replaceable eye components attached to canonical sockets.
- Preferred conversion tier for reusable skin, body, clothing and hair assets.

### Level C — Anime component replacement (optional extension)

Some anime designs require oversized eyeballs, different eyelid geometry, stylized teeth/mouth, strongly altered ears or extreme head proportions. These can exceed a safe same-mesh morph range.

In this tier, the canonical body mesh remains unchanged, but replaceable head-detail components (eyes, mouth interior, teeth, brows, lashes) or a separately versioned head component may be used. A change to body/head topology is explicitly a new mesh profile, not a same-mesh conversion.

## 3. Skin texture conversion pipeline

The skin converter operates on the source texture in UV space and must never assume that two avatars share UVs just because both are VRM.

### Inputs
- Source BaseColor/albedo texture, with declared color space.
- Canonical mesh and exact UV profile/version.
- Optional normal, roughness, AO and detail maps.
- Optional semantic masks: face, lips, eyelids, brows, ears, neck, torso, arms, hands, legs and feet.
- User controls: anime style preset, skin tone, shadow strength, blush, lip tint and detail level.
- Provenance record and source/output hashes.

### Processing stages
1. **Color-space normalization:** decode source sRGB to linear working space; preserve alpha and record color profile.
2. **Lighting/detail reduction:** estimate and reduce baked illumination, cast shadows, specular highlights, pores and fine photographic noise. Do not treat this as perfect albedo recovery; uncertain regions must be exposed for manual correction.
3. **UV-aware segmentation:** use provided masks or user-reviewed segmentation to isolate semantic skin regions. Avoid seams and do not let face-specific operations spill onto neck/body.
4. **Tone and palette design:** preserve selected base skin tone while simplifying local variation into controlled base, shadow, highlight and blush palettes. Keep gradients where needed to avoid a plastic flat appearance.
5. **Anime detail synthesis:** optionally create blush, nose tint, lip tint, eyelid tint and simplified local details on separate non-destructive overlay layers.
6. **Seam correction:** inspect UV island borders and paired seam regions; apply padding/dilation and seam-aware color matching.
7. **Output generation:** write a new BaseColor texture at source native resolution; optionally create separate detail/overlay maps. Do not upscale a low-resolution source and label it native high resolution.
8. **Review:** provide side-by-side source/output, UV checker view and 3D preview under neutral lighting. Require user approval before saving as an asset.

### Maps and material rules
- BaseColor remains sRGB.
- Normal, roughness and AO remain linear data maps; do not run anime color quantization on them.
- A realistic normal map may be disabled or attenuated for anime shading; preserve the original map and store the decision in the conversion profile.
- MToon shading parameters control cel-shadow thresholds, shade color, rim lighting and outline settings. They are material parameters, not painted into BaseColor.
- Store blush/makeup/detail as editable layers or separate maps whenever supported; do not destructively merge the only copy.
- A generated texture is a derivative of its source. The source license must permit relevant modification and redistribution before the generated result can be bundled or shared.

### Important limitation

A photo-texture filter cannot reliably remove every baked shadow, highlight, tattoo, makeup mark or photographic feature. AI-assisted inpainting/segmentation can help but must preserve UV correspondence and cannot silently invent missing surface details. Human review is required, especially around eyelids, lips, ears, neck seams, armpits, fingers and toes.

## 4. Geometry and morph contract

The shared mesh is the canonical source. Anime profile morphs must preserve:
- vertex count and vertex ordering;
- face connectivity and triangle indices;
- UV coordinates and UV channel identity;
- armature and skin-weight indexing;
- material-region IDs and semantic face/body region assignments.

Anime morphs can adjust eye spacing, eye socket depth, cheek fullness, jaw width, chin, nose prominence, head-to-body ratio within supported safe range, shoulder/waist/hip proportions and limb proportions.

The system must store per-morph min/max, neutral value, symmetry behavior, compatibility version and validation evidence. It must not imply that any arbitrary slider can safely scale eyes or reshape anatomy.

When a target design needs topology changes, the converter must stop and report that the requested archetype requires a different head/body profile. Do not silently remesh the canonical body.

## 5. Same-mesh identity and compatibility

A same-mesh conversion is verified by comparing source and target:
- topology fingerprint;
- vertex, edge, face and triangle counts;
- vertex order/connectivity identity;
- UV set names, channel indices and coordinate hashes;
- armature profile and bone-index mapping;
- skin-weight data hash or validated equivalence.

Morph target positions may differ, but base mesh identity and deformation contract must remain stable. A matching topology fingerprint alone is not sufficient if UVs, vertex order, rig or weights differ.

## 6. Clothing and hair implications

A garment fitted to the shared body may be reusable across styles if it has:
- the same compatible body profile and supported morph range;
- validated skinning and attachment data;
- no style-specific silhouette conflict;
- its own anime material/texture profile where needed.

Some outfits need anime-specific garment variants (shortened/oversized proportions, stylized folds, different collars or footwear). Such variants can still bind to the same canonical armature/body profile.

Hair can share attachment points and rig contracts, but realistic strand geometry often needs an anime hair-card or sculpted-clump variant. The system should share color palette, hair identity and attachment metadata, not falsely claim mesh equivalence.

## 7. UX workflow

1. User opens a realistic avatar.
2. Selects **Create Anime Variant**.
3. The app checks canonical mesh, UV, rig and morph compatibility.
4. The app creates a sibling variant referencing the same body mesh and UV profile.
5. User selects anime rendering preset and skin-conversion strength.
6. The app generates a preview texture and MToon material.
7. User adjusts skin tone, shadow palette, blush, eye and face morph controls.
8. The app shows compatibility warnings for garments/hair outside supported morph range.
9. User saves the anime variant separately; the realistic source remains intact.

The UI must display whether the current result is material-only, same-topology morph conversion, or component-replacement conversion.

## 8. Versioned conversion profile

Every conversion records:
- source avatar/variant and canonical body profile;
- source skin asset ID/version/hash and UV profile ID/version;
- output texture file/hash/resolution/color space;
- semantic masks and their provenance;
- conversion algorithm/version and user parameters;
- target material workflow and MToon settings;
- morph profile ID/version and applied values;
- component replacements, if any;
- source and derivative license/provenance status;
- review status and warnings.

Generated output status begins as GENERATED_REQUIRES_REVIEW. It must never be automatically promoted to a redistributable/published asset.

## 9. Acceptance tests

1. Realistic and anime variants reference the same canonical body mesh asset and UV profile.
2. Topology, UV, rig and weight compatibility checks pass.
3. Generated anime skin texture has same dimensions and UV mapping as its source.
4. BaseColor color-space metadata remains correct; data maps are not color-processed.
5. Seam review passes for face/neck/body transitions.
6. MToon preview works without modifying source PBR material.
7. Switching back to realistic restores original material, texture and morph state.
8. Morphs remain within validated ranges and do not change topology.
9. Clothing/hair compatibility is recalculated after morph changes.
10. Source and derivative license/provenance gates pass before redistribution.

## 10. Explicit non-goals and honesty rules

- Do not claim a material swap alone creates a complete anime character.
- Do not promise lossless recovery of original albedo from arbitrary photographs.
- Do not assume VRM models share UV layouts.
- Do not modify the only copy of source textures.
- Do not silently remesh or change canonical topology during same-mesh conversion.
- Do not publish generated textures without source-license and derivative-rights review.
- Do not claim real-time AI texture generation until implemented and benchmarked.


## 11. Prototype implementation status (2026-12-11)

The repository now contains a deterministic PNG stylization MVP at `tools/asset-pipeline/skin_style_converter.py`.

Implemented:
- Gaussian smoothing, RGB posterization and restrained saturation/contrast controls.
- Optional same-resolution grayscale mask (white applies stylization; black preserves source pixels).
- PNG alpha preservation and exact source/output dimensions.
- Source/output SHA-256 sidecar, algorithm version, input classification, parameter record and warnings.
- Refusal to overwrite source or existing outputs.
- `BAKED_LIGHTING` explicit opt-in and `UNKNOWN` warning behavior.
- Every output remains `GENERATED_REQUIRES_REVIEW`; redistribution is never automatically allowed.

Not implemented:
- Physically correct albedo extraction or baked-light removal.
- Semantic face/body segmentation, UV island/seam detection or seam repair.
- AI inpainting, texture synthesis, production MToon material generation or 3D preview.
- Actual VRM mesh/UV/rig compatibility verification.

The prototype is intentionally an image stylizer only. It must not be described as a complete realistic-skin-to-anime-skin conversion until it has been tested on real UV atlases and reviewed on the corresponding 3D avatar.


## 12. Browser masked stylization preview (2026-12-11)

The Skin workspace now provides a browser-side, non-destructive preview for the currently selected UV region:
- Local BaseColor and per-region grayscale PNG mask inputs.
- Optional blur-based smoothing, saturation/contrast adjustment and tonal-level quantization.
- Mask values are used as blend weights, so unmasked pixels remain unchanged and partial mask values blend proportionally.
- Original alpha is preserved and source files are never overwritten.
- The pure pixel operation lives in `packages/skin-system` and is covered by unit tests.

This remains a deterministic stylization preview, not AI skin reconstruction or physically correct albedo extraction. The exported browser PNG is diagnostic (and can include the purple mask overlay), not a production skin texture. No mesh UV projection, seam repair, anatomical validation or MToon material authoring is included.


## 13. Non-destructive skin overlay stack (2026-12-11)

Added a versioned overlay-stack contract in `assets/catalog/skin-overlay-stack.schema.json` and a dependency-free metadata validator in `packages/skin-system/src/overlay-stack.ts`.

A stack is bound to an exact body profile/version, UV profile/version, resolution and sRGB color space. Each layer has a stable ID, kind (makeup, freckles, tattoo, scar, detail or custom), texture and optional mask paths/hashes, enabled state, opacity, blend mode, explicit ordering, source license/rights and review status. The runtime helper sorts by layer order and derives the active layer list without changing the original BaseColor.

The current implementation validates metadata only. It does not decode layer images, render blend modes, validate mask dimensions/hashes against bytes, project layers to the mesh or verify anatomical placement. The stack and every imported layer remain subject to human and license review; stack approval cannot override an unapproved layer.


### RGBA overlay compositing implementation (2026-12-12)

The skin-system package now includes a non-destructive straight-alpha RGBA compositor. It supports normal, multiply, screen and add blending, per-layer opacity, source alpha and optional opaque grayscale masks. Layers are applied in the supplied order; callers can sort manifest layers by their explicit order. Input BaseColor and overlay buffers are never mutated.

The current implementation composites 8-bit sRGB channel values directly; it is not linear-light color-managed compositing. It expects decoded buffers at the exact same dimensions and does not decode files, verify declared SHA-256 values, create UV masks, or validate placement on a 3D avatar. Browser controls and real-avatar validation are still pending.
