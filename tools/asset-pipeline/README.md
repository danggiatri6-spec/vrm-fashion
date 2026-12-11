# Asset acquisition and curation pipeline

This pipeline processes files already obtained lawfully from their providers. It does not scrape websites, bypass logins, or infer a license from a filename.

## Workflow

1. Download an asset using the provider's permitted method.
2. Put it under a staging directory, e.g. \`assets/incoming/makehuman/\`.
3. Add a sidecar named exactly \`filename.ext.asset-source.json\`.
4. Run the scanner. Assets without complete provenance are excluded from the catalog.
5. Resolve all license holds before publishing a pack.
6. Run technical validation and Blender conversion separately; the current scanner does not claim a model is rigged or VRM-ready.

## Sidecar example

\`\`\`json
{
  "assetId": "mh-example-dress-001",
  "assetType": "clothing",
  "name": "Example dress",
  "sourceUrl": "https://static.makehumancommunity.org/assets/assetpacks.html",
  "creator": "MakeHuman Community / original asset author",
  "licenseId": "CC0-1.0",
  "licenseUrl": "https://creativecommons.org/publicdomain/zero/1.0/",
  "attribution": "",
  "redistributionAllowed": true,
  "modificationAllowed": true,
  "retrievedAt": "2026-12-11",
  "sourcePack": "Dress 01",
  "skeletonProfile": "makehuman-default",
  "clothingSlot": "dress",
  "occlusionRegions": ["torso", "pelvis", "upper-legs"]
}
\`\`\`

For CC-BY assets, set \`licenseId\` to \`CC-BY-4.0\` (or the exact version), set \`redistributionAllowed\` to true only after checking the terms, and fill creator/attribution. Share-alike and non-commercial terms require separate review and must not be silently accepted.

## Commands

\`\`\`bash
python tools/asset-pipeline/asset_pipeline.py scan --input assets/incoming
python tools/asset-pipeline/asset_pipeline.py scan --input assets/incoming --output assets/catalog/generated-assets.json
python tools/asset-pipeline/asset_pipeline.py extract-zip source-pack.zip --to assets/incoming/extracted
\`\`\`

The ZIP extractor rejects traversal paths, symlinks, excessive file counts, expansion above 8 GiB, and suspicious compression ratios. It does not make untrusted model files safe; scan them and only open files from trusted sources.

## VFSkin package validation

Validate a package directory containing `skin.json`:

```bash
python tools/asset-pipeline/vfskin_validate.py examples/skins/vfskin-anime-female.example --json
```

The first validator release accepts PNG texture files only. It checks the PNG signature and IHDR metadata (dimensions and channel count), safe relative paths, required face/body base-color roles, full-body coverage metadata, strict manifest enums/fields, provenance URLs and SHA-256 format, and the provenance license gate. It does not fully decode pixel data or verify PNG CRCs. WebP is described by the format roadmap but is not accepted by this validator yet.

The validator never promotes a package to `TECHNICALLY_VALIDATED` or `PUBLISHED`; passing means only `READY_FOR_TECHNICAL_REVIEW`. A package with placeholder provenance or a license hold remains on hold.

## Current limitation

This is the first curation stage. It records and hashes assets. It does not yet download MakeHuman packs, convert MHCLO/OBJ to GLB, transfer weights, generate previews, or validate VRM spring bones. Those require separate, testable adapters.


## Canonical avatar source-package audit

After downloading a complete source package through the provider's permitted method, unpack it into a staging directory and create an evidence inventory:

```bash
python tools/asset-pipeline/audit_avatar_package.py assets/incoming/makehuman-source \
  --output build/reports/makehuman-source-audit.json
```

The report lists every file, size, SHA-256, extension counts, and filename/extension-based evidence hints. It is intentionally **not an approval tool**: it cannot parse mesh topology, UVs, skin weights, morph deltas, or license scope. Its status always remains `INCOMPLETE_REQUIRES_MANUAL_REVIEW` until separate Blender-side technical inspection and component-by-component license review are completed.


## Blender technical inspection

Run the inspector with Blender's bundled Python and a locally acquired source file:

```bash
blender --background --python tools/asset-pipeline/inspect_avatar_blender.py -- \
  assets/incoming/makehuman/base-avatar.blend \
  build/reports/makehuman-base-avatar-blender.json
```

The first adapter supports `.blend`, `.glb`, `.gltf`, `.fbx`, and `.obj`. It inventories mesh counts, an index-connectivity topology fingerprint, UV layer names/counts/bounds, zero-area geometry faces, shape-key names/ranges, vertex groups and weight coverage counts, armature modifier targets, other modifiers, shared mesh-data user counts, material image-node references, armature bones, and the source file SHA-256. Missing Blender import operators now produce an explicit importer-availability error.

This is **technical evidence, not an approval**. It cannot infer whether morphs are useful facial/body controls, whether weights deform correctly, whether UV islands map to the intended body regions, whether materials look correct, or whether each component may legally be redistributed. Those require visual/DCC review and per-component license evidence. Topology fingerprints are index-sensitive and must not be treated as a cross-remesh identity key.

The pure helper tests run in normal Python CI; Blender itself is not installed in the GitHub Actions job and the DCC integration still requires a real Blender smoke test.


## MHCLO clothing/proxy metadata and fitting-map inspection

MHCLO files describe a child mesh (clothing, hair, eyes, proxies and other attached parts) and how its vertices map to the MakeHuman base mesh. The parser below reads the metadata, exact/barycentric vertex mappings, delete-vertex ranges, and linked OBJ/MHMAT files and the MHW filename hint:

```bash
python tools/asset-pipeline/mhclo_parser.py assets/incoming/makehuman/clothes/shirt/shirt.mhclo \
  --output build/reports/shirt-mhclo.json
```

Safety and interpretation:
- Referenced files must be relative, remain inside the MHCLO directory, exist, and not traverse symlinks.
- Exact mappings contain one base vertex index. Barycentric mappings contain three base vertex indices, three weights, and three offsets.
- MakeHuman stores fitting offsets in Y-up/Z-depth coordinates; the report converts them to Blender Z-up as `(x, -z, y)`.
- `delete_verts` ranges are expanded with a safety cap.
- License declarations are extracted only from an anchored license comment. Legacy copyright/license comment lines are preserved for manual review. The parser deliberately does not reproduce MPFB's documented loose substring license heuristic. The MHW field is retained as a hint because MPFB derives the effective filename by convention rather than using that declaration as an authoritative path.
- An in-file CC0/CC-BY label remains `DECLARED_UNVERIFIED`; missing, custom, NC, SA, or otherwise unknown declarations remain on hold until compared with the official pack/item license and the sidecar provenance.
- Parsing does not prove that the garment fits, has valid skin weights, or is compatible with the canonical body's topology. The output remains `TECHNICAL_EVIDENCE_COLLECTED_REQUIRES_REVIEW`.

The format reference used for this implementation is the upstream MPFB MHCLO specification: https://github.com/makehumancommunity/mpfb2/blob/master/docs/fileformats/mhclo.md


## MHM complete-character recipe inspection

An MHM file is a text recipe for reconstructing a MakeHuman character. It records body modifier values, body-part/clothing asset names and UUIDs, skeleton choice, skin material, and selected display settings; it does **not** embed the referenced mesh, textures, rigs or clothing.

Parse a recipe with:

```bash
python tools/asset-pipeline/mhm_parser.py assets/incoming/makehuman/presets/character.mhm \
  --output build/reports/character-mhm.json
```

The report inventories modifiers and asset references, preserves unknown directives, rejects unsafe skeleton/material paths and non-finite numeric values, and labels the result `RECIPE_PARSED_NOT_A_SELF_CONTAINED_AVATAR`. Asset names/UUIDs still need to be resolved against the acquired MPFB/MakeHuman asset library. A parsed MHM is useful evidence for a complete-avatar recipe, but it cannot pass the canonical-avatar gate without all referenced source assets and Blender/browser validation.

Format reference: https://github.com/makehumancommunity/mpfb2/blob/master/docs/fileformats/mhm.md


## Realistic-to-anime skin texture prototype

The first deterministic, non-destructive PNG stylizer is available:

```bash
python -m pip install Pillow
python tools/asset-pipeline/skin_style_converter.py \
  assets/incoming/skin/body_basecolor.png \
  build/previews/body_anime_basecolor.png \
  --source-map-type ALBEDO \
  --levels 6 \
  --smoothing 1.2 \
  --license-id CC-BY-4.0 \
  --json
```

Optional UV-region mask (white = stylize, black = preserve):

```bash
python tools/asset-pipeline/skin_style_converter.py source.png anime.png --mask face-region-mask.png
```

The tool writes a new PNG and a sibling `.style-conversion.json` sidecar containing source/output SHA-256, resolution, parameters, algorithm version, source map classification, license identifier and warnings. It refuses to overwrite source/output files, preserves alpha, requires exact mask dimensions, and marks every result `GENERATED_REQUIRES_REVIEW`. Derivative redistribution is always false until a separate human license review.

**Known MVP limits:** this is Gaussian smoothing plus RGB posterization and modest color/contrast adjustment. It does not recover physically correct albedo, understand skin semantics, repair UV seams, generate missing details, or create MToon material files. A `BAKED_LIGHTING` source requires an explicit opt-in and produces a warning; `UNKNOWN` is also warned. The default classification is UNKNOWN. Do not use the output as a finished skin without a 3D preview and manual review.

## UV semantic region mask packages

UV region masks bind semantic areas to one exact body profile, UV profile and resolution. The v1 contract and validator are documented in [UV Region Mask Set v1](../../docs/UV_REGION_MASKS_V1.md) and [uv-region-mask.schema.json](../../assets/catalog/uv-region-mask.schema.json).

Validate a package containing uv-regions.json:

    python tools/asset-pipeline/uv_region_mask_validate.py assets/incoming/uv-mask-set --json

The validator checks safe paths, symlinks, PNG decoding, 8-bit grayscale mode, dimensions, SHA-256, non-empty masks, required region IDs and optional non-zero pixel overlap. It never certifies anatomical semantics: a valid package is only READY_FOR_HUMAN_REVIEW, and the semanticReviewGranted field is always false. No real mask set is included until a canonical body/UV profile is acquired and manually reviewed.

## Compose UV region masks for targeted skin styling

After validating a UV region package, combine one or more regions into a single grayscale mask using per-pixel maximum blending:

    python tools/asset-pipeline/uv_mask_compose.py assets/incoming/uv-mask-set build/masks/face-neck.png --regions face,neck --json

The compositor validates the source package first, records each selected source mask hash and the body/UV profile identity, and writes a sidecar. The result is always GENERATED_REQUIRES_REVIEW and derivative redistribution is false. Pass the generated PNG to skin_style_converter.py with --mask to restrict stylization to the selected UV regions.
