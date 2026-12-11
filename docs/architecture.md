# Architecture

## 1. System overview

VRM Fashion Studio is one application with two first-class creation styles: realistic and anime. The editor and core data contracts are shared; style-specific geometry, proportions, textures, and materials are supplied through adapters and asset profiles.

```text
apps/web
  ├── shared editor shell and workspaces
  ├── avatar viewport (Three.js)
  ├── style selector and capability-driven controls
  ├── asset browser (style/license/type filters)
  └── project persistence

packages
  ├── avatar-core          avatar recipe, variants, slots, lifecycle
  ├── scene-runtime        Three.js scene and camera
  ├── vrm-runtime          VRM load, rig and expression adapters
  ├── body-system          body presets, morph profiles, morph runtime and rig metadata
  ├── face-system          semantic face controls and style-specific morph mappings
  ├── morph-runtime        non-destructive morph application, history and preset handling
  ├── skin-system          skin materials and texture sets
  ├── hair-system          hair assets and spring-bone metadata
  ├── clothing-system      garment fitting, slots and occlusion
  ├── style-contract       style IDs, capabilities and compatibility
  ├── style-realistic      realistic body/face controls and PBR profile
  ├── style-anime          anime body/face controls and MToon profile
  ├── asset-schema         versioned asset manifests and provenance
  └── vrm-exporter         VRM/GLB assembly and validation

tools/blender-pipeline
  ├── import/export helpers
  ├── rig and weight validation
  ├── garment preparation
  └── texture baking utilities
```

## 2. One editor, two asset systems

The application must not fork into separate realistic and anime products. Both styles use the same project lifecycle, workspace navigation, asset browser, equip/unequip commands, save/load behavior, validation reporting, and export entry points.

Style-specific adapters provide body and face controls, supported material workflows, asset compatibility rules, and optional workspace capabilities. The UI renders controls from these capabilities rather than duplicating the whole editor.

A style change on an existing avatar is not a material toggle. It creates or updates a sibling style variant through an explicit conversion workflow. Geometry, UVs, textures, morph targets, hair, and garment meshes may need replacement.

## 3. Canonical avatar foundation

Each supported style is built around a complete, validated canonical avatar resource set, not an abstract UV layout. The canonical package includes body/head geometry, UV sets, skin maps, humanoid rig and weights, face/body morph inventory, material definitions, hair and clothing compatibility contracts, export evidence, and per-component provenance. See [Canonical Avatar Standard v1](CANONICAL_AVATAR_STANDARD_V1.md), [Unified Body Mesh Standard v1](unified-body-mesh-standard.md), and [canonical avatar manifest schema](../assets/catalog/canonical-avatar.schema.json).

The preferred cross-style path shares the exact canonical body/head mesh, UV coordinates, vertex order, topology, armature indexing and skin weights. Each style variant can reference that same body asset while using its own validated morph profile, skin artwork and material settings. The anime skin converter creates derivative textures in the source UV space; PBR and MToon remain independent material instances. Some anime designs may use replaceable eye/mouth/hair components or a separately versioned head profile, but those are explicitly marked as component replacement rather than same-mesh conversion. See [Realistic ↔ Anime Style Conversion v1](realistic-to-anime-style-conversion.md).

Both styles must implement the same editor-level contracts. A VRM import is only a candidate until it passes the complete-package gate. No profile may claim real topology counts, hashes, morph targets, or license permissions before the actual asset is inspected.

## 4. Avatar composition

An avatar variant is assembled from independently addressable components:

- Base body: mesh, UV sets, humanoid skeleton, morph targets, material regions, and style profile.
- Skin profile: material parameters and texture maps; it does not own body topology.
- Face: face geometry or body-linked head mesh, morph targets, and style-specific control metadata.
- Hair: one or more skinned or rigid meshes, attachment metadata, optional spring-bone setup.
- Clothing: garment mesh, skeleton binding, fitting metadata, material slots, and body-occlusion metadata.
- Accessories: rigid or skinned assets attached to named humanoid bones or attachment nodes.
- Expressions: style-neutral expression intent mapped to VRM expression bindings and source morph targets.

The base body remains the canonical skeleton owner for an avatar variant. Wearables declare compatible skeleton and body profiles and may use a retargeting/normalization step during import.

## 5. Shared contracts and style-specific profiles

Shared contracts include Avatar Recipe, project/variant identity, semantic humanoid bone mapping, wearable slots, body-region occlusion vocabulary, expression binding layer, spring-bone metadata, provenance, and export validation.

### Realistic style

- MakeHuman / MPFB may provide source bodies, morphs, skin assets, and garment starting points.
- Realistic body and face proportions and deformation requirements.
- PBR metallic-roughness material workflow with optional normal, roughness, AO, and related maps.
- Realistic hair and garment geometry, separately fitted and validated.

MakeHuman/MPFB are optional import and authoring sources, not runtime dependencies or the canonical application data model.

### Anime style

- Dedicated stylized/anime base bodies and face geometry.
- Style-specific proportions, facial controls, UVs, and morph targets.
- MToon-compatible material workflow and stylized shading controls.
- Stylized hair silhouettes and anime-proportioned garments.

Changing a realistic material to MToon does not create an anime character. The anime profile requires suitable geometry, face design, and assets.

## 6. Character identity and variants

A project may contain multiple avatar variants under one character identity, such as a realistic variant and an anime variant. Variants may share descriptive metadata, palette intent, hair/eye color choices, outfit concepts, and pose labels.

Do not assume variants can share mesh topology, UVs, skin textures, morph targets, clothing geometry, or skinning weights. Each variant retains independent geometry and asset references.

## 7. Clothing and body occlusion

Clothing must not destructively edit the source body. Each garment declares body regions that can be hidden while equipped (for example torso, upper arms, or legs). The runtime combines active garment occlusion masks and restores regions when garments are removed.

Initial milestone: region-level visibility groups. Later milestone: per-vertex masks or body variants for better seam and clipping control.

Clipping mitigation is layered:
1. compatible body-shape range and garment fit metadata;
2. body-region occlusion;
3. corrective morphs / garment morph targets;
4. optional runtime cloth simulation only where performance permits.

## 8. Non-destructive face and body editing

Face and Body workspaces use a shared semantic control vocabulary with separate realistic/anime morph profiles. Authored morph targets are preferred; procedural deformation is restricted to asset-specific adapters with validated safe ranges. React owns parameter state and undo/redo history; Three.js applies morph influences without reloading the model. Source geometry remains unchanged. Morph profile schema: `assets/catalog/morph-profile.schema.json`; full specification: [Face and Body Morph System](face-body-morph-system.md).

Face-shape controls are distinct from VRM expression states. Garments declare supported body-shape ranges and may provide corrective morphs; otherwise the editor warns about fit compatibility.

## 9. Web runtime

The browser runtime should keep rendering independent from UI state. React owns editor state and commands; a Three.js adapter applies changes to the scene. Expensive geometry operations should be isolated from routine UI updates.

Initial target:
- desktop browser first;
- mobile viewing and lightweight edits later;
- graceful capability checks for WebGL/WebGPU and memory constraints.

## 10. Versioned asset manifest

Every body, face, skin, hair, garment, and accessory has a versioned manifest. Style-bound assets declare `realistic` or `anime`; only independently validated cross-style assets may declare `shared`.

Manifests record:
- schema version, asset ID, type, style, and display metadata;
- file references and hashes;
- license, attribution, source, and redistribution permission;
- compatible skeleton and body profiles;
- material workflow and slots;
- morph target mappings;
- attachment or clothing slot;
- body occlusion regions for garments;
- physics metadata where relevant.

Never distribute an asset unless its license and provenance are recorded.

## 11. VRM export

Export assembles the selected avatar variant and equipped assets, normalizes humanoid bone mappings, validates style-specific material support and expressions, and emits VRM 1.0 or GLB. The exporter must report unsupported or lossy features rather than silently dropping them.

Validation checklist:
- humanoid bone mapping and hierarchy;
- mesh skin indices and weights;
- material compatibility and export support;
- expression/morph target references;
- spring bone and collider references;
- texture dimensions and encoding;
- asset license/provenance report.

## 12. Candidate open-source foundations

These are candidates for evaluation, not approved dependencies:

- Three.js and `@pixiv/three-vrm` for browser rendering and VRM interoperability.
- MakeHuman / MPFB for realistic base-body generation and Blender-side workflows.
- Blender for garment authoring, retopology, UVs, weight transfer, and export preparation.
- Dedicated anime base meshes and assets from individually reviewed sources.

Before integration, record repository activity, supported formats, code license, asset license, and whether the component can be used without imposing incompatible distribution obligations.

See [Dual-Style System Specification](dual-style-system.md) for the detailed style contract and acceptance criteria.
