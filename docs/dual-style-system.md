# Dual-Style System Specification

## Product decision

VRM Fashion Studio is one application with two first-class creation styles:

- `realistic`: realistic human proportions and physically based materials.
- `anime`: stylized proportions and anime-oriented shading, including VRM MToon.

This is not two applications or two unrelated body foundations. The editor, project model, asset browser, wardrobe operations, validation framework, and export workflow are shared. Both styles use one canonical body topology, vertex order, UV profile, and armature contract so the core wardrobe can be reused. Realistic and anime use distinct morph profiles, skin artwork/material settings, face styling, and may use style-specific hair or garment variants. See [Unified Body Mesh Standard v1](unified-body-mesh-standard.md).

## 1. User experience

The user chooses a style when creating an avatar, and can keep multiple style variants under one character/project identity. Switching an existing avatar's style must be an explicit conversion or creation of a sibling variant; it must never silently replace geometry or discard unsupported features.

The same editor workspaces are available in both styles:

- Body and proportions
- Face and expressions
- Skin and materials
- Hair
- Clothing
- Shoes and accessories
- Pose and preview
- Import, validation, and export

Style-specific controls may be shown or hidden by capability metadata, not by forking the whole UI.

## 2. Shared contracts

Both styles use the same versioned contracts for:

- Avatar Recipe and project identity
- Asset manifest, provenance, license, and content hash
- Canonical humanoid semantic bone map
- Wearable slots and equip/unequip lifecycle
- Body-region occlusion vocabulary
- Expression names and VRM expression binding layer
- Spring-bone and collider metadata model
- Import validation reports and export pipeline
- Asset browser search, filtering, and pack installation

The canonical bone map is semantic. Source rigs may have different names, proportions, rest poses, or bone hierarchy details; import adapters normalize them to the contract and record any unsupported mappings.

## 3. Style-specific asset profiles

### Realistic profile

- Body sources: MakeHuman / MPFB and other individually licensed realistic base meshes.
- Geometry: realistic proportions expressed on the shared canonical topology through validated realistic morph profiles.
- Face: realistic facial proportions and expression shapes.
- Skin: PBR metallic-roughness material with base color and optional normal, roughness, AO, and other supported maps.
- Hair: realistic hair cards, strand meshes, scalp caps, and physically plausible material response.
- Clothing: realistic garment geometry and materials; garment fitting and weight transfer validated against supported body profiles.
- Authoring: Blender-based preparation is the initial supported offline pipeline.

MakeHuman/MPFB are import sources and authoring aids, not runtime dependencies and not the canonical application data model.

### Anime profile

- Body sources: prefer the shared canonical body mesh when the requested anime archetype fits its validated morph range; use a separately versioned stylized base only when the required silhouette cannot be achieved without topology changes.
- Geometry: stylized body and head proportions expressed on the shared canonical topology through validated anime morph profiles. A material swap alone is not considered a full anime conversion.
- Face: anime eye, nose, mouth, and facial proportion systems with dedicated expression shapes; oversized eye/mouth components may be replaceable assets.
- Skin: UV-preserving anime skin texture conversion from a compatible realistic skin source, plus a non-destructive stylized color and shading profile; MToon-compatible material configuration where supported.
- Hair: stylized clumps/cards/meshes with intentional silhouette and spring-bone setup.
- Clothing: anime-proportioned garment meshes or separately validated variants.
- Authoring: Blender or other DCC tools may prepare assets; importers normalize them to the shared contracts.

## 4. Cross-style character variants

A character identity may own more than one avatar variant. The preferred realistic-to-anime conversion keeps the exact same canonical body mesh, UV coordinates, rig and weights, then derives an anime skin texture in the same UV space and applies validated anime morphs. This path is tracked in [Realistic ↔ Anime Style Conversion v1](realistic-to-anime-style-conversion.md). Variants can share non-geometric design metadata such as:

- Character name and description
- Palette and color intent
- Eye and hair color choices
- Outfit concept and wardrobe references
- Selected expression and pose labels

Both variants retain the same canonical body topology, UV and rig contract. They do not automatically share morph-target names/weights, skin artwork, face-detail assets, hair geometry, or garment variants. A garment is shared only after fit tests across both styles and their supported body-shape ranges. Cross-style conversion is a guided asset-generation workflow. It must declare whether it is material-only, same-topology morph conversion, or component replacement. It may require manual review or replacement of face-detail, hair, and clothing assets; it must never claim a topology-changing result is same-mesh.

## 5. Asset taxonomy and storage

Use style as an explicit first-level dimension for style-bound assets:

```text
assets/
  library/
    shared/
      rigs/
      expressions/
      poses/
      accessories/
      materials/
    realistic/
      bodies/
      faces/
      skins/
      hair/
      clothing/
      shoes/
    anime/
      bodies/
      faces/
      skins/
      hair/
      clothing/
      shoes/
    incoming/
    generated/
```

The taxonomy is logical; large binary packs should be distributed through Git LFS or versioned releases according to repository policy. An asset that genuinely supports both styles belongs in `shared` only when its geometry, rigging, material behavior, and license have been validated for both. Do not classify an asset as shared merely because its file format is GLB.

## 6. Manifest requirements

Every style-bound asset should declare `style` as `realistic` or `anime`. Assets that have been independently validated for both may declare `shared`. The style field is compatibility metadata, not a visual-quality rating.

Material metadata should identify its workflow, for example `pbr-metallic-roughness` or `mtoon`. A mesh may provide multiple material variants, but each variant must explicitly declare its workflow and supported renderer/export path.

Body and garment assets should also declare compatible body profiles, skeleton profile, morph compatibility, and occlusion regions where applicable. Do not claim universal garment fitting.

## 7. Runtime and export boundaries

- React owns project and editor state.
- The shared avatar core owns composition, slots, lifecycle, and compatibility checks.
- Style adapters resolve style-specific body presets, face controls, and material behavior.
- Three.js renders the assembled scene.
- The VRM adapter maps the normalized avatar to VRM 1.0 semantics and validates output.

Both styles target VRM 1.0 / GLB, but export validation must report unsupported or lossy features. Do not silently convert PBR materials to MToon or vice versa and imply visual equivalence.

## 8. Acceptance criteria

1. One application can create, save, reopen, and export both styles.
2. The same editor workspaces and project schema work for both styles.
3. Each style loads its own body, face, skin, hair, and garment assets.
4. Equip/unequip and body occlusion work without destructively modifying the source body.
5. The asset browser filters by style, asset type, license status, and pack.
6. A character can have realistic and anime sibling variants without assuming shared geometry.
7. Export validation checks humanoid mapping, materials, expressions, spring bones, and asset provenance for either style.
8. No asset is bundled unless its individual license and redistribution permission are recorded.


## 9. Character project data model

A character identity may contain one or more independent style variants. The shared identity stores descriptive information and design intent; each variant stores its own body, face, skin, skeleton/body profile, morph values, equipped asset references, expression/pose presets, and export settings.

The initial JSON Schema is `assets/catalog/avatar-recipe.schema.json`. A two-variant example is available at `examples/avatar-recipes/two-style-character.example.json`. The example uses explicit placeholder asset IDs and is documentation only; it is not a ready-to-load avatar until those IDs are replaced with curated assets.

This separation allows the same character concept to have realistic and anime implementations while retaining the same canonical body topology, UV and rig contract. Style-specific morph mappings, skin artwork, and garment fit variants remain independently versioned.
