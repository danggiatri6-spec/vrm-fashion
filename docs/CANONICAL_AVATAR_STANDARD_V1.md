# Canonical Avatar Standard v1

## 1. Decision

VRM Fashion selects a **complete, redistributable avatar resource set** as the foundation of each supported style. The project does not define a UV layout in isolation and then attempt to force unrelated avatars into it.

A canonical avatar is a versioned, validated asset package that supplies the body, face, UVs, skin materials, humanoid rig, deformation data, and the attachment contracts needed by the editor. Both styles must use the same canonical body topology, vertex order, UV profile, and armature/weight-index contract. Style-specific morphs, skin artwork, face styling, hair, and validated garment variants sit above that shared foundation.

A VRM file alone is not automatically a complete canonical avatar. It may be accepted as an import source or preview model while failing the canonical requirements below.

## 2. Required package contents

| Domain | Required evidence |
|---|---|
| Geometry | Full body and head meshes, named mesh parts/material regions, topology fingerprint, units, coordinate system, rest pose |
| UV | Named UV sets, UV channel indices, atlas layout, body-region coverage, seam and overlap policy, texture resolution limits |
| Skin | Face and body base-color maps; neck continuity; material definitions; optional normal, roughness, AO, opacity and detail maps |
| Rig | Humanoid skeleton, bone hierarchy, bind/rest pose, skin weights, bone-name mapping and validated weight ranges |
| Face deformation | Semantic facial controls mapped to actual morph targets, supported ranges, neutral values and symmetry metadata |
| Body deformation | Shape keys/morph targets for proportions and body archetypes; variants must preserve vertex count, vertex order, face indices, canonical UV coordinates, armature indexing and skin-weight indexing |
| Hair | At least one compatible hair asset or a documented hair attachment/rigging contract; spring-bone metadata where applicable |
| Clothing | At least one compatible garment or a documented garment fitting contract, body compatibility range, skinning and occlusion metadata |
| Materials | Realistic PBR material mapping or anime MToon mapping, with source textures and documented conversions |
| Export | VRM 1.0 and/or GLB round-trip test evidence, humanoid mapping, expressions and spring-bone validation where supported |
| Provenance | Source URL, creator, exact license identifier/version, attribution, modification and redistribution permissions, source hashes |

A package can be marked SPECIFICATION_ONLY, INCOMPLETE, HOLD_FOR_LICENSE_REVIEW, COMPLETE_FOR_REVIEW or CANONICAL_READY only according to the validation gates below. Missing binaries or unknown facts must remain explicit; never fabricate topology hashes, counts, morph targets, or license permissions.

## 3. Canonical profile identity

Each canonical package declares:
- canonicalAvatarId and immutable semantic version;
- style: realistic or anime;
- bodyProfileId and uvProfileId, each versioned;
- exact mesh asset paths and SHA-256 hashes;
- topology fingerprint derived from canonicalized mesh topology, not from a filename;
- vertex and triangle counts for every canonical mesh;
- coordinate system, units, rest pose and armature profile;
- UV set names/indices and atlas metadata;
- morph target inventory and semantic mappings;
- skin/material asset inventory;
- hair/clothing compatibility references;
- provenance and redistribution gate status.

The topology fingerprint must be computed from a deterministic representation of vertex/face connectivity and relevant mesh identity. A change to topology, vertex order, UV coordinates, armature contract, or morph-target semantics requires a new profile version and compatibility review. Do not silently reuse an existing profile ID.

## 4. Stable deformation contract

Face and body editing must be non-destructive. A canonical base mesh owns the vertex topology. Face and body shape variants are morph targets or shape keys on that same topology.

A shape variant is compatible only if it preserves vertex count and ordering, face/triangle connectivity, UV set count/indices/coordinates, and canonical armature/skin-weight indexing. If any of these change, it is a new mesh/profile, not a normal slider value. This makes skin textures, fitted garments, hair attachments and morph mappings reusable across supported body-shape ranges.

## 5. Two style families, one editor contract

- realistic: realistic proportions, PBR metallic-roughness materials, realistic face/body morph mappings.
- anime: stylized proportions and facial geometry, MToon-capable materials, anime-specific morph mappings.

Both provide the same semantic editor intents (for example eye spacing, jaw width, shoulder width and waist width), but map them to style-specific morph targets and safe ranges.

**Preferred conversion path:** realistic and anime variants may reference the exact same canonical body/head mesh, UV profile, vertex order, topology, humanoid rig and skin weights. Anime skin artwork is regenerated in the existing UV space, while the material changes from PBR to MToon and validated topology-preserving morphs create the stylized silhouette. This is the primary same-mesh workflow.

Some anime archetypes require different eye, mouth, eyelid or head-detail components. These may be replaceable components or separately versioned head profiles; they must not be misrepresented as same-mesh conversion. Extreme stylization that requires remeshing is outside the same-mesh path.

A style conversion creates or updates a sibling avatar variant, preserving the realistic source. It is not merely a material toggle. See [Realistic to Anime Style Conversion v1](realistic-to-anime-style-conversion.md) and [style conversion profile schema](../assets/catalog/style-conversion-profile.schema.json).

## 6. Resource acquisition and license gate

The project is non-commercial, but that does not imply unrestricted redistribution. Every component must be reviewed at the individual asset/license level.

- Prefer CC0 or licenses that explicitly permit modification and redistribution under the project's use.
- Preserve required attribution and license notices.
- Hold NoDerivatives assets when conversion, retopology, texture baking or other modification is required.
- Hold unknown, custom, platform-restricted or unclear redistribution terms.
- A downloadable/free asset is not presumed embeddable.
- Keep code licenses separate from model, texture, hair and garment licenses.

A canonical avatar cannot become CANONICAL_READY while any required component is held for license review.

## 7. Validation states

- SPECIFICATION_ONLY: contract exists; no real asset is claimed.
- INCOMPLETE: one or more required components/evidence are missing.
- HOLD_FOR_LICENSE_REVIEW: source or redistribution permissions are unresolved.
- COMPLETE_FOR_REVIEW: all required files and metadata are present; technical and legal review remain.
- CANONICAL_READY: technical validation and license review have passed.

Automated validation may move an asset to COMPLETE_FOR_REVIEW; it must never self-approve licensing or publish an asset.

## 8. Acceptance tests

A canonical avatar candidate must pass:
1. all required package files exist and match declared hashes;
2. mesh topology fingerprints and counts match the manifest;
3. all required body regions have valid UV coverage;
4. face and body morph targets exist and preserve topology;
5. humanoid hierarchy and skin weights validate;
6. skin/material maps load with declared color-space and channel semantics;
7. at least one hair path and one clothing path are demonstrated or their contracts are fully specified;
8. VRM/GLB export/import round-trip is checked for the supported feature set;
9. every bundled component passes provenance and redistribution review.

## 9. Initial implementation policy

Do not invent a canonical body mesh or claim a complete avatar exists until the actual licensed package has been acquired and validated. The first implementation milestone is to evaluate complete candidate resource sets, compare their completeness and license compatibility, then adopt one canonical avatar per style. Existing third-party VRM files remain import candidates unless they meet this full contract.
