# Canonical Avatar Candidate Evaluation — 2026-12-11

This is a research shortlist, not an approval record. A candidate becomes canonical only after the actual files are acquired, inspected, hashed, tested in Blender/browser, and individually license-reviewed.

## Decision summary

| Style | Candidate | Current assessment | Decision |
|---|---|---|---|
| Realistic | MakeHuman / MPFB2 CC0 core asset system | Strongest complete-resource foundation found: stable basemesh, morph targets, rigs, skin/material assets, clothing and hair asset ecosystem. | **Primary candidate; validate/export into our own package.** |
| Realistic | VRM Avatar Maker (ffunch/vrm-avatar-maker) | Existing browser implementation demonstrates MakeHuman assets assembled into complete VRM 1.0/GLB avatars with skins, hair, clothes, humanoid rig, expressions and spring bones. Its README and ASSETS catalog declare CC0 avatar assets and MIT code. | **Reference implementation and asset-pipeline audit target**, not automatic wholesale adoption. |
| Realistic | HumanForge (abdulrehman043/humanforge) | Documents a MakeHuman/MPFB-based 3D package with body, targets, skins, rig, weights, expression units, hair and clothing; asset license file declares CC0 for the listed assets. | **Secondary candidate/reference**; inspect current package and exact per-item provenance. |
| Anime | AniForge (beijixingdeyan/AniForge) | Has procedural anime-style generation and a base-mesh route using CC0 rigged assets, but current evidence does not establish a complete reusable package with production skin maps, comprehensive morph inventory, full wardrobe/hair catalog and export-tested avatar source. | **Prototype/reference only; not canonical yet.** |
| Anime | OpenGameArt “Base Rigged Stylized Humanoid Character (YW)” | CC0 stylized rigged and textured base character. Public description does not establish the complete face/body morph, skin, hair, wardrobe and export package required here. | **Possible component, not a canonical avatar.** |
| Anime | VRoid sample models A–Z | .vroid and VRM sample models can be edited for general character use, but the published terms explicitly prohibit using contained data to develop a character-creation service or diverting it into an existing character-creation service. | **Reject for VRM Fashion's built-in base assets.** |

## Realistic candidate: MakeHuman / MPFB2

Evidence:
- MPFB documents a stable hm08 basemesh; changing body shape moves vertices while preserving the same vertex/face topology. This is valuable for reusable UVs, skin textures, morph targets and garment fitting.
- MPFB's asset license separates GPLv3 program code from CC0 asset data. Its asset definition explicitly includes base mesh, proxies, targets/modifiers, textures, clothes, rigs, poses and expressions.
- MPFB HumanService assembles basemesh, macro/micro targets, rigs, clothing/body-part assets and skin/eye materials, and serializes the complete character definition to JSON/MHM.
- The VRM Avatar Maker project demonstrates a browser-oriented path from MakeHuman/MPFB assets to VRM 1.0 and GLB, with humanoid bones, expressions, spring bones, editable recipes and a curated CC0 catalog.
- HumanForge provides another implementation reference for a web-oriented MakeHuman/MPFB asset package and explicitly lists CC0 source assets.

Primary references:
- MPFB asset license: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md
- MPFB basemesh contract: https://static.makehumancommunity.org/mpfb/docs/assets/basemesh_and_helpers.html
- MPFB HumanService: https://github.com/makehumancommunity/mpfb2/blob/master/docs/services/humanservice.md
- VRM Avatar Maker: https://github.com/ffunch/vrm-avatar-maker
- VRM Avatar Maker per-item asset catalog: https://github.com/ffunch/vrm-avatar-maker/blob/main/ASSETS.md
- HumanForge: https://github.com/abdulrehman043/humanforge
- HumanForge asset license inventory: https://github.com/abdulrehman043/humanforge/blob/main/LICENSE.ASSETS.md

Important restrictions:
- MPFB source code is GPLv3; MPFB graphical assets are CC0. Keep code and asset licensing separate.
- Do not assume every MakeHuman community pack is CC0. Inspect the individual .mhclo / .mhmat metadata and the source license. The VRM Avatar Maker pipeline explicitly filters catalog entries by each item's license header.
- Do not use a third-party avatar generator's code as a substitute for validating the actual model assets and their topology.
- We should reuse the CC0 asset data and independently implement our runtime/editor contracts. Any third-party code integration requires a separate code-license review.

## Anime candidate gap

No anime candidate found in this initial search meets the complete canonical package gate with sufficiently clear evidence. A single rigged stylized GLB is not enough. The required package still needs a full head/body source mesh, stable UVs, complete skin/material maps, usable face and body morph targets, compatible rig/weights, hair, clothing, and per-component redistribution rights.

AniForge is worth inspecting for procedural mesh and Blender authoring ideas, but its current public description is not proof that its bundled base assets meet our complete package gate. The OpenGameArt YW model is a possible CC0 component only; it is not accepted as the full base avatar.

VRoid sample models A–Z must not be used as built-in canonical assets: their current published terms prohibit using the model data to develop a character-creation service. This conflicts directly with VRM Fashion's purpose. Reference: https://vroid.pixiv.help/hc/en-us/articles/4402394424089-VRoidPreset-A-Z

## Required validation before adoption

For each shortlisted candidate:
1. Download the complete original source package and preserve its upstream version/commit and archive hashes.
2. Inspect actual body/head meshes, topology, vertex order, UV sets, seams, overlaps and material regions in Blender.
3. Record real topology fingerprints, vertex/triangle counts and coordinate/rest-pose conventions.
4. Enumerate all face/body morph targets and verify that they preserve topology and work on the canonical mesh.
5. Validate humanoid bone hierarchy, bind pose, vertex groups and skin weights.
6. Enumerate skin, hair, clothing, shoes and accessory assets; record each source, creator and exact license independently.
7. Build a small set of test exports to GLB and VRM 1.0; load them in the existing Three.js / three-vrm viewer.
8. Test a garment and hair item across several extreme body-shape presets and verify clipping/occlusion behavior.
9. Only after all gates pass, create the canonical manifest and mark it CANONICAL_READY.

## Immediate implementation direction

- Begin realistic asset validation against MPFB2 + the CC0 MakeHuman system asset pack, using VRM Avatar Maker as a practical export/catalog reference.
- Keep the anime canonical avatar unselected. Continue searching for a genuinely complete CC0 or otherwise redistributable anime resource set; if none exists, author a complete project-owned set from individually licensed components rather than promoting a partial base mesh.
- Do not connect semantic face/body sliders to a candidate until its actual morph inventory has been inspected and mapped.


## Updated official MPFB2 acquisition findings — 2026-12-11

The official MPFB2 documentation confirms that MPFB2 2.0.8 and later is distributed as a Blender extension, with separate asset-pack downloads. MPFB2 requires Blender 4.2 or newer; the getting-started guide recommends the **MakeHuman system assets** pack as the baseline dependency. MPFB2 and MakeHuman share the same asset formats and system assets, including the base mesh and body modifications.

The upstream license statement is unusually clear and suitable for our intake pipeline: MPFB2 code is GPLv3, while its bundled graphical data is CC0 1.0. The declared asset scope includes base mesh/proxies, targets/modifiers, textures, MHCLO clothing, rigs, poses, expressions and mesh-related JSON. This supports the realistic candidate decision, but does not prove that an unacquired source archive has passed our own topology, UV, morph, skin-weight, and export tests.

The official asset-pack index provides a more precise acquisition plan than a blanket “all MakeHuman assets are CC0” assumption:
- CC0 system packs and target packs can be considered for the first base-body/morph batch.
- CC0 material packs include female, male and non-natural skin collections.
- CC0 mesh packs include hair, dresses, pants, shirts, shoes, gloves and accessories.
- A substantial group is explicitly CC-BY, not only animal/furry targets and eye materials. The current index also places several clothing, hair, footwear, accessories and body-part packs in CC-BY categories (for example Hair 02/03, Dress 02/03, Shoes 02/03, Pants 02/03, Shirts 02/03, and selected hats/jewelry/masks). These must be separately attributed and cannot be silently merged into a CC0-only bundle.

**Current decision remains unchanged:** MPFB2/MakeHuman is the primary realistic canonical candidate, but it is not yet approved. The repository still contains no acquired MPFB2 asset archive, no Blender-generated report from a real model, and no verified VRM export from this candidate.

Official references:
- MPFB2 license split: https://github.com/makehumancommunity/mpfb2/blob/master/LICENSE.md
- Asset pack index: https://static.makehumancommunity.org/assets/assetpacks/index.html
- MPFB2 getting started: https://static.makehumancommunity.org/mpfb/docs/getting_started.html
- Asset download instructions: https://static.makehumancommunity.org/assets/downloadassets.html
- MPFB2 vs MakeHuman asset compatibility: https://static.makehumancommunity.org/mpfb/faq/differences_between_mpfb2_and_makehuman.html


## Anime candidate re-evaluation — AniForge + CC0 KayKit/Quaternius bases

AniForge is a useful Blender-side reference for a procedural anime/NPR pipeline and a small CC0 base-mesh library. Its README describes ten installed characters (five KayKit Adventurers and five Quaternius humanoids), with rigging and textures, and its base-mesh specification documents GLB/glTF/BLEND ingestion. The assets are installed into the user's Blender configuration directory rather than bundled inside the AniForge plugin ZIP.

However, AniForge's own base-mesh contract currently limits existing base meshes to height scaling and material/lighting changes; it explicitly says head-to-body ratio changes are not yet supported on that route and hair/clothing are not separately swappable. The documented Blink/Smile/Mouth_Open keys are automatically generated heuristically when needed, not evidence of a comprehensive authored face/body morph library. Therefore:

- **Accept as a technical reference and possible CC0 anime starting assets.**
- **Do not approve as the canonical anime avatar package.**
- Before using any of its ten character files, download the upstream files, hash them, verify each source license and attribution record, and inspect the actual geometry, UVs, textures, rig/weights and expressions in Blender.
- If a KayKit/Quaternius base is selected, VRM Fashion must add its own validated face/body morph system, skin/material coverage, separable hair and clothing interfaces, and export-tested VRM humanoid mapping.

References:
- AniForge README and stated asset-install behavior: https://github.com/beijixingdeyan/AniForge
- AniForge base-mesh contract: https://github.com/beijixingdeyan/AniForge/blob/main/docs/BASEMESH.md
- AniForge license: https://github.com/beijixingdeyan/AniForge/blob/main/LICENSE
