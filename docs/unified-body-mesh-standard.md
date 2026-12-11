# Unified Body Mesh Standard v1

## Status
Accepted product/architecture direction. Exact topology, UV coordinates, vertex counts, and mesh binaries remain unselected and unverified. This document defines the contract; it does not claim that a production-ready mesh has already been acquired.

## 1. Decision

VRM Fashion will use **one canonical full-body topology and UV contract for both realistic and anime characters**. The same canonical body mesh is the reference for skin, body morphs, garment authoring, fit validation, and clothing compatibility.

Realistic and anime are appearance/deformation profiles over this common body foundation, not independent body-topology families. Style differences are expressed through authored shape keys/morph targets, face-shape profiles, skin textures, hair, garment styling, and material/shading profiles (PBR versus MToon).

This supersedes the earlier allowance for unrelated realistic and anime body topologies wherever that would fragment the core wardrobe. A third-party model with different topology may still be imported as a preview or converted through a controlled retopology/transfer workflow, but it is not canonical and its garments are not automatically compatible.

## 2. What “same mesh” means

The canonical body profile fixes all of the following:
- vertex count and stable vertex ordering;
- polygon/triangle connectivity and stable face indexing;
- canonical UV set names, channel indices, and UV coordinates;
- body-region/material assignment vocabulary;
- humanoid armature contract, bind pose, and skin-weight vertex indexing;
- neutral reference pose, units, coordinate convention, and scale;
- semantic morph-control inventory and the compatibility rules for each morph.

A profile change affecting topology, vertex order, face connectivity, canonical UVs, or rig/weight indexing is a new incompatible body-profile version. It must not be silently treated as an ordinary avatar preset.

The mesh may be split into render/material submeshes only if their source vertex identity and canonical indexing are preserved by the package contract. Splitting or merging must not create an untracked topology fork.

## 3. Two styles on one topology

Both style profiles reference the same `bodyProfileId` and topology fingerprint:
- `realistic`: human-like neutral shape, realistic body/face morph ranges, PBR skin/material profile.
- `anime`: stylized body proportions and silhouette through dedicated shape keys, anime face/eye/feature shapes, stylized skin maps and MToon profile.

The two styles may have different default morph values, safe ranges, material maps, and face-detail assets. Morph names and weights are not assumed identical; semantic control IDs are shared and mapped through profile-specific validated mappings.

If the stylized result cannot be achieved within the shared topology without unacceptable deformation, the correct response is to revise the canonical topology before garment production, not to quietly introduce an incompatible anime body fork.

## 4. Garment compatibility contract

A garment is authored against the canonical body topology, neutral pose, armature, and declared body-shape envelope. Its manifest must identify:
- canonical body profile ID and compatible version range;
- source body topology fingerprint used during authoring;
- canonical armature and bind-pose profile;
- garment mesh topology/hash and skin-weight validation;
- supported semantic body morph IDs and supported ranges;
- garment corrective morphs or deformation-driver mappings where needed;
- body regions to occlude while equipped;
- style/material variants, if the same garment geometry supports both styles.

A garment may be shared between realistic and anime only when it passes fit and deformation tests across both style profiles and their supported shape envelopes. Otherwise it has two style-specific garment variants that still target the same canonical body topology and rig.

## 5. Skin and UV contract

The canonical body UV layout is shared by realistic and anime skin variants. Each skin package must cover the required face/body regions and declare the exact UV profile ID/version and texture dimensions. Realistic and anime may have different texture artwork and material settings, but a texture cannot claim compatibility merely because its dimensions match.

A separate optional decal/detail UV set may be added only through a versioned canonical profile change. UV seams, neck continuity, hidden-body coverage, and texture padding must be tested before approving the profile.

## 6. Shape editing and fitting

Body shape changes are non-destructive morph values on the canonical topology. Garments must either:
1. support the relevant morphs directly (matching garment corrective shapes or validated drivers), or
2. declare a narrower supported shape range and show a fit warning outside it.

No universal automatic fitting claim is allowed. The editor must report unsupported body profiles, missing corrective morphs, and out-of-range body values before export.

## 7. Import and conversion policy

- Canonical assets: exact topology/UV/rig match; full wardrobe compatibility subject to declared morph ranges.
- Compatible derivatives: preserve canonical topology and UVs; validate hashes, morph inventory, and rig.
- External VRM/GLB imports: preview/import candidates only until topology, UV, rig, and morph compatibility are measured.
- Retopologized assets: new candidate profile; not compatible with canonical garments until explicitly remapped and tested.
- Do not infer compatibility from matching bone names, vertex count alone, or visual similarity.

## 8. Acceptance gates

The canonical body is not selected until an actual candidate passes:
1. stable topology fingerprint and exact vertex/face counts;
2. stable vertex ordering and canonical UV coordinates;
3. full skin UV coverage and seam review;
4. humanoid rig, bind pose, and skin-weight validation;
5. realistic and anime silhouette/morph proof on the same topology;
6. garment deformation tests across the supported body-shape envelope;
7. texture transfer and skin continuity tests;
8. VRM/GLB export and re-import checks;
9. redistribution/license review for every bundled component.

## 9. Implementation sequence

1. Select and freeze a canonical body topology candidate.
2. Build topology/UV/rig fingerprint tooling and a neutral diagnostic skin.
3. Validate realistic and anime shape-key feasibility on that same body.
4. Author one test garment and prove it follows both style profiles.
5. Freeze the body profile ID/version before bulk clothing acquisition.
6. Only then expand the wardrobe and skin library.

**Critical rule:** Do not acquire or author a large clothing library against arbitrary VRM models. Freeze the canonical body contract first.
