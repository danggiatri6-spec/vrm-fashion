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


## Additional source candidates (per-item review required)

| Source | Useful categories | Redistribution notes | Status |
|---|---|---|---|
| Sketchfab downloadable CC assets | Hair, clothing, shoes, accessories, rigged characters | Do not mirror the whole platform. Download API requires user authentication; model attribution and license must travel with downstream use. Each model's exact CC license must be checked. | Connector/importer candidate only |
| Mint free 3D model collections | Standalone clothing, shoes, accessories, some human and stylized models | The collection pages currently describe listed models as CC0, but verify the exact model page, source provenance, and download terms before adding any file to a shipped pack. Standalone props are not automatically wearable/rigged garments. | Candidate; not yet approved for bundled pack |

Links:
- Sketchfab license agreement: https://sketchfab.com/licenses
- Sketchfab Download API guidelines: https://sketchfab.com/developers/download-api/guidelines
- Sketchfab Download API flow: https://sketchfab.com/developers/download-api/downloading-models
- Mint clothing and wearable collection: https://mint.gg/free-3d-models/collection/clothing-shoes-and-wearables
- Mint human collection: https://mint.gg/free-3d-models/collection/realistic-humans

## Important distinction: a model is not necessarily wearable clothing

A large public model library may contain millions of props, static fashion displays, or clothed people, but that does not make them avatar-ready garments. For the VRM wardrobe, prioritize assets that have:
- a garment-only mesh (not a full-body posed character);
- a usable UV/material layout;
- skinning weights compatible with the canonical humanoid rig, or enough source geometry to rig and weight-transfer it;
- a documented body-size range or fitting reference;
- body-region occlusion metadata;
- a license that permits redistribution as a reusable asset.

Static shoes, glasses, bags, hats, and jewelry can be packaged as rigid accessories after validation. Garments that are not rigged must go through the Blender fitting/weight-transfer pipeline before being marked as wearable.

## Download and curation workflow

1. Fetch source metadata and the exact license record.
2. Download only items that permit redistribution.
3. Scan archive paths and file types; reject unsafe archives and unexpected executables.
4. Convert source formats to GLB where appropriate, retaining original source files in the source archive when allowed.
5. Normalize scale, axes, skeleton names, materials, and texture sizes.
6. Generate previews and calculate SHA-256 hashes.
7. Validate in the browser viewer and test equip/unequip.
8. Write the per-asset manifest and license notice.
9. Publish the curated pack as a versioned release or Git LFS pack.


## MakeHuman Asset Packs: concrete collection targets

The official MakeHuman Asset Packs index is more useful than treating the application installer as one monolithic source. It lists separately downloadable categories and their licenses. Initial collection targets include:

- **CC0 system assets:** proxies, eyes, teeth, system clothes/hair materials and poses.
- **CC0 targets:** arms, cheeks, ears, hands and nose deformation targets.
- **CC0 skin materials:** natural female skins, natural male skins and non-natural/stylized skins.
- **CC0 meshes:** dresses, pants, shirts/tops, shoes/boots, hair, glasses, gloves, hats/caps, beards/moustaches, eyebrows and eyelashes.
- **CC0 poses:** sitting, sports, standing, dramatic/fantasy and fighting poses.
- **CC-BY collections:** certain animal/furry target packs and some eye-material packs. These must remain in a separately attributed pack and must not be mixed into a CC0-only release.

Official indexes:
- https://static.makehumancommunity.org/assets/assetpacks.html
- https://static.makehumancommunity.org/assets/assetpacks/

This is a source inventory, not a statement that all assets have been downloaded or converted. Each downloaded file still needs an individual sidecar and hash.

## First implementation: local curation pipeline

The repository now contains:
- `tools/asset-pipeline/asset_pipeline.py`: safe ZIP extraction and provenance/hash catalog generation.
- `tools/asset-pipeline/README.md`: sidecar format and operating instructions.
- `assets/catalog/asset-manifest.schema.json`: versioned asset metadata schema.
- `assets/incoming/README.md`: staging-area rules.

The pipeline deliberately does not infer licenses or claim that an OBJ/FBX is wearable. The next technical stages are MHCLO/OBJ ingestion, canonical skeleton mapping, weight transfer, GLB conversion, preview generation, and VRM validation.


## Dual-style asset organization

VRM Fashion is one application with two style-specific asset families and a shared compatibility layer. Organize curated assets using this logical taxonomy:

```text
assets/library/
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

- `realistic`: assets authored and validated for realistic body proportions, face design, and PBR workflow.
- `anime`: assets authored and validated for stylized body proportions, anime facial design, and MToon or declared stylized workflow.
- `shared`: only assets independently validated for both styles. A common file format or humanoid bone naming alone does not establish cross-style compatibility.
- `incoming`: uncurated source files with mandatory provenance sidecars.
- `generated`: derived and normalized outputs, each linked to its source asset records.

Every style-bound manifest should set `style` to `realistic` or `anime`; cross-style assets may use `shared` only after technical validation. Set `materialWorkflow` explicitly (for example `pbr-metallic-roughness` or `mtoon`). Record compatible body profiles for garments. Keep original source files and derived files linked by provenance; do not overwrite originals during conversion.

The character/project model may keep realistic and anime variants under one character identity. Variants may share descriptive metadata and design intent, but mesh topology, UVs, textures, morph targets, weights, and fitted garments remain independently addressable unless compatibility is demonstrated.

See [Dual-Style System Specification](dual-style-system.md) for the editor, runtime, and export contracts.


## Non-commercial project license policy

VRM Fashion is currently distributed as a non-commercial project. The asset pipeline may consider CC-BY-NC and CC-BY-NC-SA assets only when the exact asset license permits redistribution and the planned modifications, and the sidecar records `projectUse: "non-commercial"`. Attribution must be retained where required. NoDerivatives licenses remain on hold because skin normalization, UV conversion, recoloring, and style conversion create adaptations. A free download or a non-commercial project description is not evidence of redistribution permission. Custom creator terms and platform restrictions take precedence and require documented review.

The scanner is intentionally conservative: it places missing permission fields, missing CC-BY attribution, unknown/custom terms, NoDerivatives terms, and non-commercial assets without an explicit non-commercial project context into `HOLD_FOR_LICENSE_REVIEW`. Passing this automated gate means only that the metadata is internally complete enough for technical review; it is not a legal opinion or final publication approval.


## MPFB2 acquisition baseline — official pack structure and license split

The current MPFB2 distribution is an extension for Blender 4.2 or newer. Since MPFB2 2.0.8, the official documentation recommends installing through Blender's extension platform; the graphical asset packs are downloaded separately. The official getting-started guide identifies **MakeHuman system assets** as the first required pack for a useful setup (skins, eyes, teeth and related system data).

The upstream license split is explicit:

- MPFB2 program code: GPLv3.
- MPFB2 bundled graphical data: CC0 1.0, including base mesh/proxies, targets and modifiers, textures, MHCLO clothing, rigs, poses, expressions and mesh-related JSON data.
- MakeHuman community-contributed assets are not automatically covered by the core CC0 statement. Use the license shown for each pack/item and preserve creator attribution where required.

### First acquisition batch

| Priority | Official pack/category | Upstream license evidence | VRM Fashion use | Intake status |
|---|---|---|---|---|
| P0 | MakeHuman system assets | CC0 | Base mesh support, proxies, eyes, teeth and system dependencies | Acquire and inspect |
| P0 | Skins 01 / Skins 02 / Skins 03 | CC0 | Female, male and non-natural skin/material candidates | Acquire and inspect; verify coverage and UV compatibility |
| P0 | Arms 01 / Cheek 01 / Ears 01 / Hands 01 / Nose 01 | CC0 | Realistic shape-target source candidates | Acquire and inspect; map semantics only after actual target review |
| P1 | Hair 01 and Hair editor functional pack | CC0 per official pack index | Hair geometry/editor reference and hair asset candidates | Acquire and inspect |
| P1 | Dress 01, Pants 01, Shirts 01, Shoes 01, Gloves 01 | CC0 per official pack index | First wearable-fitting and occlusion test set | Acquire and inspect |
| P1 | Poses 01 / Poses 02 and system poses | CC0 | Pose and rig smoke tests | Acquire and inspect |
| HOLD | Animal 02/03/04 and System eye materials 03 | CC-BY per official pack index | Optional attributed extension pack, not the CC0 core pack | Hold pending attribution records |

The official index also lists additional CC0 packs (including shoes, skirts, suits and underwear) and later additions. Do not hard-code the table above as the complete upstream inventory; refresh the official index during each acquisition batch. A pack's declared license is an intake lead, not a substitute for hashing the downloaded archive and recording the original item-level metadata.

### Official acquisition references

- MPFB2 downloads and extension-platform migration: https://www.makehumancommunity.org/mpfb/downloads.html
- MPFB2 getting started (Blender version and system asset pack): https://static.makehumancommunity.org/mpfb/docs/getting_started.html
- Downloading assets and asset-pack installation: https://static.makehumancommunity.org/assets/downloadassets.html
- Current asset-pack index and category-level license declarations: https://static.makehumancommunity.org/assets/assetpacks/index.html
- MPFB2 license split and asset scope: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md
- MPFB2 source-code license: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.CODE.md
- MPFB2 bundled-asset license: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.ASSETS.md

**Acquisition rule:** the first realistic source package to inspect is the official MPFB2 extension plus the MakeHuman system asset pack and the P0 CC0 packs above. Keep the MPFB2 GPLv3 toolchain outside the browser application's shipped runtime; only bring separately verified asset data and our own conversion outputs into VRM Fashion.


### Explicit CC-BY pack boundary (do not include in the CC0-only core)

The current official index lists a broader CC-BY group than only animal/furry targets and eye materials. It includes, among others: Animal 02/03/04; Bodyparts 02/03/06; Dress 02/03; Equipment 02/03; Glasses 02; Hair 02/03; Hats 03/04; Jewelry02; Masks02; Pants02/03; Shirts02/03; Shoes02/03; Skirts02; Suits03/04; Underwear02/03; and System eye materials03. Verify the exact creator/attribution text on each pack page before redistribution. Keep these in a separate attributed catalog/pack rather than describing them as CC0.

The CC0 index also includes additional packs beyond the first P0/P1 batch, such as Hats01/02, Jewelry01, Masks01, Skirts01, Suits01/02/05, Underwear01/04, Bodyparts01/04/05, and the functional Hair editor / Visemes / Faceunits packs. The official index is the source of truth and can change; refresh it before each release.


## Anime procedural/reference source: AniForge

[AniForge](https://github.com/beijixingdeyan/AniForge) is a MIT-licensed Blender 4.2+ procedural anime/NPR character generator. Its documentation describes ten CC0 rigged base characters (five KayKit Adventurers and five Quaternius humanoids), installed into the user's Blender configuration directory rather than bundled inside the plugin archive. Its procedural generator and toon-material workflow are useful references for our anime editor and rendering path.

**Intake boundary:** AniForge's own base-mesh contract currently supports height scaling and material/lighting takeover for imported bases; head/body ratio changes and independently swappable hair/clothing are not supported on that route. Blink/Smile/Mouth_Open keys may be generated heuristically. This is not a complete canonical avatar package for VRM Fashion. The ten base files are not included in our repository and have not been downloaded or inspected. Verify the KayKit/Quaternius source terms and preserve the AniForge installer attribution record before any inclusion.

- AniForge repository and MIT code license: https://github.com/beijixingdeyan/AniForge
- Base mesh specification: https://github.com/beijixingdeyan/AniForge/blob/main/docs/BASEMESH.md
- AniForge README documents the ten CC0 base characters and installation path: https://github.com/beijixingdeyan/AniForge#readme


### Direct system-pack archive

The official pack page currently links the CC0 system archive at:

`https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip`

The page reports the archive as approximately 267 MB and lists its included source items (including proxy meshes, skins, hair, clothing, eyes, brows, lashes, teeth and tongue) with CC0 declarations. Download it from the official source, then preserve the original ZIP and calculate its SHA-256 before extraction. The archive was **not** downloaded into this development environment in this session, so no archive hash or technical inspection result is recorded.
