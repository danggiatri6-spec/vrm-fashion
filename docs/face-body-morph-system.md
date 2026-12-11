# Non-Destructive Face and Body Morph System

## Status
Accepted product requirement; technical design specified; runtime implementation not yet verified.

## Product requirement
The same VRM Fashion Studio editor provides intuitive face sculpting (捏脸) and body-shape editing for realistic and anime avatars. Users see changes immediately, undo/redo them, save presets, and restore the original shape without damaging source meshes.

Non-destructive means the source asset and original morph data remain unchanged. The editor stores parameter values in the Avatar Recipe and applies them through a runtime deformation layer. It does not repeatedly bake edits into source geometry.

## 1. User workflow
1. Select a realistic or anime avatar variant.
2. Open Face or Body workspace.
3. Adjust a named slider; the viewport updates while dragging.
4. Optionally enter a numeric value or reset an individual control/group.
5. Save a named preset or save values into the current variant.
6. Undo/redo edits and compare before/after.
7. Export only after compatibility and deformation validation.

Support mouse, touch, keyboard increments, numeric entry, and symmetry lock. Show common controls first; keep fine adjustments in an advanced section.

## 2. Two deformation layers

### Layer A — authored morph targets (preferred)
Use mesh morph targets / blend shapes for high-quality artist-authored deformations. Examples: eye_width, jaw_width, nose_bridge, waist_width, hip_width, shoulder_width, thigh_volume.

Each body/face asset manifest declares morph profile ID and version, supported control IDs, target names and direction/range mapping, symmetry, compatible body profile/topology, and VRM export support.

Morph targets are topology-bound. Never apply a target to an incompatible mesh because its name happens to match.

### Layer B — procedural deformation adapter (fallback)
For assets without a complete authored morph set, an adapter may map a restricted set of controls to parameterized deformation operations. It must preserve UVs, normals, tangents, skin weights, vertex groups, and morph-target consistency, or explicitly rebuild/revalidate affected data.

Procedural deformation must use asset-specific safe ranges and be validated against self-intersection, severe stretching, and silhouette defects. It must not rewrite the source asset. Disable unsupported controls with an explanation rather than pretending the edit worked.

The first browser MVP prioritizes authored morph targets. Procedural deformation is a later, asset-specific enhancement.

## 3. Face control taxonomy
The control vocabulary is semantic and style-neutral; actual target mappings are style-specific.

- Overall: face width, face height, face fullness.
- Eyes: eye size, width, spacing, height, angle, upper/lower eyelid openness.
- Brows: brow height, angle, spacing.
- Nose: bridge height/width, length, tip size, nostril width.
- Mouth: mouth width, lip fullness, position, corner angle.
- Cheeks: cheek fullness, cheekbone prominence.
- Jaw and chin: jaw width, jaw angle, chin width, length, projection.
- Ears: ear size, angle, position.
- Fine adjustments: left/right asymmetry where supported.

Realistic profiles use subtle anatomically plausible ranges and fine controls. Anime profiles use style-specific eye scale/spacing, simplified nose/mouth, face outline and chin controls, with wider stylization ranges where the model supports them.

Do not force both styles to use the same numeric ranges or target names. Semantic control IDs are shared; profile mappings and limits are not.

## 4. Body control taxonomy
- Overall proportions: height, head-to-body ratio, torso length, leg length, arm length, overall volume, muscle/softness profile.
- Upper body: shoulder width/slope, chest width/depth/volume, bust volume/spacing, ribcage width, upper-arm and forearm volume.
- Midsection: waist width/depth, abdomen volume, hip width, pelvis width, torso taper.
- Lower body: buttock projection/volume, thigh volume/spacing, calf volume, ankle width, foot size.
- Hands and feet: hand size, palm width, finger length (only when supported), foot length and width.

Controls are anatomy-neutral. Do not force gender labels or fixed body archetypes. Optional presets may be offered, but supported parameters remain independently editable.

## 5. Parameter and profile contract
- Persist stable semantic control IDs, never translated UI labels.
- Persist normalized values and profile/version identifiers in the Avatar Recipe.
- Each asset profile defines min, max, default, step, unit/label hints, supported styles, and mappings to one or more morph targets.
- Initial normalized range recommendation: -1.0..1.0; naturally one-sided controls may use 0.0..1.0.
- Clamp to profile limits and show the effective value.
- Do not infer missing targets or silently ignore unknown IDs. Report unsupported controls.
- Localize labels/help text separately from stable IDs.
- Use deterministic composition; do not accumulate transforms from prior slider frames.

## 6. Runtime behavior and performance
- React owns control values and undo/redo command history.
- Avatar deformation adapter updates morph influences and asset-specific procedural mappings.
- Three.js updates morph influences / geometry buffers without reloading the model.
- Coalesce drag updates to animation frames; do not rebuild the scene or re-import per pointer event.
- Recompute bounds/normals only when required by the deformation method.
- Debounce persistence; never write every pointer movement to remote storage.
- Provide reset-one, reset-group, reset-all, undo, redo, symmetry lock, before/after comparison, and named presets.
- Respect mobile memory/GPU limits and disable unsupported high-cost operations.

## 7. Clothing and downstream compatibility
Body edits can affect garment fit. Every garment declares compatible body profiles and supported shape ranges. Runtime checks the current values, applies body-region occlusion, applies garment corrective morphs if provided, and warns when the body shape exceeds the garment's supported range.

Do not claim universal automatic fitting. Later milestones may add Blender-side weight transfer, corrective morph generation, and optional cloth simulation.

## 8. VRM export
Before export, verify morph target references and weights, humanoid skeleton and skin weights, expression morphs, supported VRM expression bindings, and unsupported/lossy features. Preserve applied morph values in project metadata where appropriate.

Face-shape morphs and expression morphs are separate. Neutral face shape is base geometry; happy, angry, blink, and surprised are expression states mapped to VRM expressions.

## 9. Acceptance criteria
1. Face and Body workspaces exist in the shared editor for both styles.
2. A supported slider updates the viewport continuously without reloading the model.
3. Reset, undo, redo, symmetry, numeric entry, and named presets work.
4. Values persist in the correct style variant and survive close/reopen.
5. Unsupported controls are visibly disabled or reported.
6. Garment fit compatibility is checked after body changes.
7. Export validates morph targets, expressions, skeleton, and weights.
8. Normal editing never destructively modifies source geometry.

## 10. Implementation sequence
- Phase A: schema and semantic control catalog.
- Phase B: runtime morph adapter using authored morph targets.
- Phase C: Face and Body UI with slider/numeric controls, undo/redo, reset, and presets.
- Phase D: per-style morph profiles and bundled starter bodies with validated morphs.
- Phase E: garment shape-range checks and corrective morph support.
- Phase F: export validation and regression fixtures.
