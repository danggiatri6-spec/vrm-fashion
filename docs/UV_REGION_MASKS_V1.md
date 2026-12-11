# UV Region Mask Set v1

Status: implemented structural validator; anatomical review remains manual.

## Purpose

A UV region mask set maps semantic editing regions to one exact body/UV profile and texture resolution. It is not a generic UV template and must never be reused on a different UV profile merely because the image dimensions match.

## Package layout

    <mask-set-id>/
      uv-regions.json
      masks/
        face.png
        neck.png
        torso.png
        arms.png
        hands.png
        legs.png
        feet.png

## Manifest contract

The manifest records:
- body profile ID/version and UV profile ID/version;
- exact width/height shared by all masks;
- 8-bit grayscale PNG masks (L channel);
- mask values: 0 = outside, 255 = full influence, intermediate values = partial influence;
- required semantic region IDs and overlap policy;
- SHA-256 for every mask;
- source/license provenance and explicit modification/redistribution flags;
- semantic review state.

The supported v1 regions are face, neck, torso, arms, hands, legs and feet. Projects may mark a subset as required for a specific editing operation, but a full-skin workflow should require all seven. Left/right limbs may be added in a future schema version rather than silently changing v1 semantics.

## Overlap semantics

DISALLOW rejects any pixel where two masks have non-zero influence. ALLOW permits overlap for intentional blended transitions (for example, a neck/torso transition), but the overlap must be visually reviewed. Partial grayscale values are preserved; the validator treats any non-zero value as active for overlap detection.

## Validation

Run:

    python tools/asset-pipeline/uv_region_mask_validate.py assets/incoming/uv-mask-set --json

The validator verifies manifest fields, safe relative paths, symlink rejection, PNG decoding, grayscale mode, dimensions, non-empty masks, SHA-256, required-region presence and optional overlap policy. It is bounded to 16,777,216 pixels per mask (4096 × 4096).

A structurally valid package is only READY_FOR_HUMAN_REVIEW. The validator always returns semanticReviewGranted: false; it cannot tell whether a mask actually covers the face, neck, torso or limbs on the mesh. Anatomical correctness requires opening the mask on the declared UV layout and checking it against the corresponding mesh in a 3D viewer. License flags are evidence only and are not legal approval.

## Current limitations

- PNG only; 8-bit grayscale only.
- No automatic UV island extraction or anatomical segmentation.
- No Blender mesh-to-mask rasterization yet.
- No seam continuity or morph-extreme coverage test.
- No sample mask set is shipped because no canonical body/UV profile has been approved.
