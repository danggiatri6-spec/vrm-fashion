# Architecture Decision Records

This log records durable product and technical decisions. New decisions are appended with a date, status, rationale, and consequences. Superseded decisions remain in the log and are marked accordingly.

## ADR-0001 — One application supports realistic and anime creation

- **Date:** 2026-12-11
- **Status:** Accepted
- **Decision:** VRM Fashion Studio is one application with two first-class style families: realistic and anime.
- **Rationale:** Users should not need separate programs or duplicate workflows to create different visual styles.
- **Consequences:** Editor workspaces, project lifecycle, asset browser, save/load, validation, and export entry points are shared. Style-specific controls and asset profiles are supplied through adapters.

## ADR-0002 — Shared contracts, independent style-bound geometry

- **Date:** 2026-12-11
- **Status:** Superseded for canonical body topology and wardrobe by ADR-0006
- **Decision:** Share semantic humanoid, wearable-slot, occlusion, expression-intent, provenance, and export contracts; do not force sharing of meshes, UVs, textures, morph targets, weights, faces, or fitted garments.
- **Rationale:** Realistic and anime bodies have different proportions, topology, facial design, and garment fit requirements.
- **Consequences:** A cross-style asset must pass validation for both styles before it can be catalogued as `shared`.

## ADR-0003 — One character identity may contain multiple style variants

- **Date:** 2026-12-11
- **Status:** Accepted
- **Decision:** A character project may contain realistic and anime sibling variants.
- **Rationale:** The same character concept may need multiple visual representations without losing identity or design intent.
- **Consequences:** Shared metadata such as name, palette, and outfit concept is stored separately from each variant's body, face, skin, hair, garments, morphs, and export settings. See `assets/catalog/avatar-recipe.schema.json`.

## ADR-0004 — Curate and redistribute only assets with verified rights

- **Date:** 2026-12-11
- **Status:** Accepted
- **Decision:** Only package assets whose individual license and redistribution rights are recorded and allow redistribution.
- **Rationale:** Upstream software licenses do not automatically cover bundled models, textures, or third-party downloads.
- **Consequences:** Every asset retains source, creator, license, attribution, retrieval metadata, and hash. Unverified assets remain on hold or use provider-authorized user-side import.

## ADR-0005 — MakeHuman/MPFB are realistic asset sources, not the application runtime

- **Date:** 2026-12-11
- **Status:** Accepted
- **Decision:** Evaluate MakeHuman/MPFB as optional realistic body and asset-generation/import sources; do not make them the runtime foundation or assume they generate production anime assets.
- **Rationale:** VRM Fashion needs its own style-independent project model and dedicated anime geometry pipeline.
- **Consequences:** MakeHuman/MPFB assets are normalized through import tools and Blender-side preparation into the application's asset contracts.


## ADR-0006 — One canonical body mesh for both styles

- **Date:** 2026-12-11
- **Status:** Accepted
- **Decision:** Realistic and anime variants must use one canonical full-body topology, vertex ordering, UV profile, and armature/weight-index contract. Style differences are represented through style-specific morph profiles, skin artwork/materials, face styling, and validated garment variants.
- **Rationale:** A shared clothing library is not achievable if each style or imported avatar has unrelated body topology and UV layouts. Matching skeleton names alone is insufficient.
- **Consequences:** Freeze and validate the canonical body before bulk garment authoring or asset acquisition. A topology/UV/rig change creates an incompatible profile version. Garments must declare supported body-shape ranges and pass deformation tests. External VRM/GLB models remain noncanonical until validated or converted. This supersedes the topology-independence allowance in ADR-0002 for the canonical body and wardrobe; it does not require sharing skin artwork, face details, hair meshes, or every garment design.
- **Specification:** [Unified Body Mesh Standard v1](../unified-body-mesh-standard.md).
