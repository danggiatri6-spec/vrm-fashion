# Resource Library Catalog

This catalog tracks reusable source projects and asset libraries for bundling into VRM Fashion. "Approved" means the upstream license statement currently supports redistribution of the relevant asset category; it does not mean every item in that library has already been downloaded, converted, or tested.

## Bundling policy

1. Bundle assets only when the specific asset's license and provenance permit redistribution.
2. Keep code and graphical assets under separate license records. A tool may be GPL/AGPL while its bundled models and textures are CC0.
3. Never copy marketplace content, user uploads, VRoid/VRM community avatars, or Sketchfab downloads in bulk without checking each asset's exact license and redistribution permissions.
4. Preserve source URL, creator, license identifier, license URL, retrieval date, original filename, and SHA-256 for every packaged asset.
5. Store large binary assets using Git LFS or versioned release bundles, not ordinary Git blobs.
6. For assets that cannot be redistributed, store metadata and an importer/downloader that retrieves them from the original provider only after the user accepts the provider's terms.
7. Do not include human likenesses, celebrity scans, or identifiable real-person images without appropriate rights and consent.

## Initial source register

| Source | Resource categories | License evidence | Planned use | Status |
|---|---|---|---|---|
| MakeHuman core assets | Base human mesh, proxies, morph targets, skin textures, clothes, poses, expressions | MakeHuman states core graphical assets are CC0; code is AGPL | Seed base-body and morph library; convert selected assets to normalized GLB/VRM-compatible forms | Approved for asset review and bundling; each file still needs provenance record |
| MPFB2 bundled assets | Base mesh, proxies, targets, modifiers, textures, clothes, rigs, poses, expressions | MPFB2 states code GPLv3 and bundled graphical assets CC0 | Blender-side asset generation and conversion pipeline; keep GPL tool isolated from web app | Approved for asset review and bundling; do not merge GPL code into proprietary components |
| Poly Haven | PBR textures, HDRIs, 3D environment props | Poly Haven states all assets are CC0 and redistributable | Skin/material test library, studio lighting, environment and accessory material samples | Approved; select only relevant assets and retain source metadata |
| Three.js / three-vrm | Runtime libraries, VRM loading/rendering | Software licenses must be pinned and recorded from upstream repositories | Web viewport and VRM import/export runtime | Dependency review required; not a model asset library |
| Blender | DCC application and asset pipeline | Blender software license and bundled content must be reviewed separately | Optional authoring/conversion pipeline | Tool integration only |

## Source links

- MakeHuman license: https://www.makehumancommunity.org/about/license.html
- MakeHuman source: https://github.com/makehumancommunity/makehuman
- MPFB2 source and license split: https://github.com/makehumancommunity/mpfb2
- MPFB2 asset license: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.ASSETS.md
- MPFB2 code license: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.CODE.md
- Poly Haven license: https://polyhaven.com/license
- Poly Haven library: https://polyhaven.com/
- three-vrm: https://github.com/pixiv/three-vrm
- VRM specification: https://vrm.dev/

## Asset categories to populate

### Human body and anatomy
- Female and male base bodies, with a non-sexual anatomical nude base for fitting and skin creation.
- Multiple body proportions and age/body-shape presets where source rights permit.
- Humanoid skeleton, vertex groups, corrective morphs, and body-region masks.
- Separate head/body UV layouts and texture templates.

### Skin and face
- Realistic skin material presets and legally redistributable texture maps.
- Stylized/anime skin presets.
- Face morphs, eye shapes, brows, mouths, teeth, and expression presets.
- Neutral, non-identifying sample textures; no scraped real-person face photos.

### Hair
- Short, medium, long, curly, straight, tied, braided, and stylized hair assets.
- Hair cards/strands, scalp caps, color palettes, and spring-bone metadata.

### Clothing
- Underwear/base layers, tops, shirts, jackets, dresses, skirts, trousers, shorts, coats, and swimwear where source licenses permit.
- Shoes, socks, hosiery, gloves, and hats.
- Garment slot metadata, body-region occlusion masks, and body-shape compatibility.

### Materials and environment
- PBR maps: base color, normal, roughness, metallic, AO.
- Studio HDRIs, neutral preview environments, and material swatches.

### VRM-ready presets
- Complete sample avatars in realistic and anime styles.
- Expression sets, humanoid mapping, spring bones, and sample wardrobe combinations.
- Each sample must be assembled only from assets whose redistribution rights are recorded.

## Per-asset manifest schema

Each packaged asset must have a sidecar JSON manifest with:
- `schemaVersion`, `assetId`, `assetType`, `name`, `sourceUrl`;
- `creator`, `licenseId`, `licenseUrl`, `attribution`;
- `retrievedAt`, `originalFilename`, `sha256`;
- `format`, `fileSize`, `previewImage`;
- `skeletonProfile`, `bodyShapeCompatibility`, `materialSlots`;
- `clothingSlot`, `occlusionRegions`, `springBoneProfile` as applicable.

## Packaging tiers

- `core`: small assets required for a usable first launch; bundled with the app or first-run offline pack.
- `standard`: broader clothing, hair, skin, and material library; downloadable as versioned packs.
- `optional`: large source libraries and high-resolution textures; opt-in download with clear size and license display.

The goal is a rich out-of-box library without making the initial web application download unnecessarily huge.
