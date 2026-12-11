# Architecture

## 1. System overview

The application is split into a browser editor, an avatar runtime, asset pipelines, and export/validation.

```text
apps/web
  ├── editor shell and workspaces
  ├── avatar viewport (Three.js)
  ├── asset browser
  └── project persistence

packages
  ├── avatar-core          avatar recipe, slots, lifecycle
  ├── scene-runtime        Three.js scene and camera
  ├── vrm-runtime          VRM load, rig and expression adapters
  ├── body-system          body presets, morphs and rig metadata
  ├── skin-system          skin materials and texture sets
  ├── hair-system          hair assets and spring-bone metadata
  ├── clothing-system      garment fitting, slots and occlusion
  ├── style-realistic      PBR material profile
  ├── style-anime          stylized proportions and MToon profile
  ├── asset-schema         versioned asset manifests
  └── vrm-exporter         VRM/GLB assembly and validation

tools/blender-pipeline
  ├── import/export helpers
  ├── rig and weight validation
  ├── garment preparation
  └── texture baking utilities
```

## 2. Avatar composition

An avatar is assembled from independently addressable components:

- Base body: mesh, UV sets, humanoid skeleton, morph targets, material regions.
- Skin profile: material parameters and texture maps; it does not own the body topology.
- Hair: one or more skinned or rigid meshes, attachment metadata, optional spring-bone setup.
- Clothing: garment mesh, skeleton binding, fitting metadata, material slots, and body-occlusion metadata.
- Accessories: rigid or skinned assets attached to named humanoid bones or attachment nodes.
- Expressions: VRM expression definitions and morph-target bindings.

The base body remains the canonical skeleton owner. Wearables must declare compatible skeleton requirements and may use a retargeting/normalization step during import.

## 3. Clothing and body occlusion

Clothing must not destructively edit the source body. Each garment declares body regions that can be hidden while equipped (for example torso, upper arms, or legs). The runtime combines active garment occlusion masks and restores regions when garments are removed.

Initial milestone: region-level visibility groups. Later milestone: per-vertex masks or body variants for better seam and clipping control.

Clipping mitigation is layered:
1. compatible body-shape range and garment fit metadata;
2. body-region occlusion;
3. corrective morphs / garment morph targets;
4. optional runtime cloth simulation only where performance permits.

## 4. Visual styles

Realistic and anime styles share the avatar recipe, skeleton contract, asset slots, and export pipeline, but may use different body presets, face proportions, texture conventions, and material implementations.

- Realistic: PBR metallic-roughness workflow, normal/roughness/AO maps, carefully licensed skin textures.
- Anime: stylized proportions and MToon-compatible materials, with controlled shading ramps and outline settings.

A garment may provide style-specific material variants or separate geometry variants when proportions differ substantially.

## 5. Web runtime

The browser runtime should keep rendering independent from UI state. React owns editor state and commands; a Three.js adapter applies changes to the scene. Expensive geometry operations should be isolated from routine UI updates.

Initial target:
- desktop browser first;
- mobile viewing and lightweight edits later;
- graceful capability checks for WebGL/WebGPU and memory constraints.

## 6. Versioned asset manifest

Every body, hair, garment, and accessory asset has a versioned manifest. Minimum fields:

- schema version and asset ID;
- asset type and display metadata;
- file references and hashes;
- license and attribution;
- compatible skeleton/profile;
- material slots;
- morph target mappings;
- attachment or clothing slot;
- body occlusion regions (for garments);
- physics metadata where relevant.

Never distribute an asset unless its license and provenance are recorded.

## 7. VRM export

Export assembles the selected body and equipped assets, normalizes humanoid bone mappings, validates materials and expressions, and emits VRM 1.0 or GLB. The exporter must report unsupported features rather than silently dropping them.

Validation checklist:
- humanoid bone mapping and hierarchy;
- mesh skin indices and weights;
- material compatibility;
- expression/morph target references;
- spring bone and collider references;
- texture dimensions and encoding;
- asset license/provenance report.

## 8. Candidate open-source foundations

These are candidates for evaluation, not approved dependencies:

- Three.js and `@pixiv/three-vrm` for browser rendering and VRM interoperability.
- MakeHuman / MPFB for base-body generation and Blender-side workflows.
- Blender for garment authoring, retopology, UVs, weight transfer, and export preparation.

Before integration, record repository activity, supported formats, code license, asset license, and whether the component can be used without imposing incompatible distribution obligations.
