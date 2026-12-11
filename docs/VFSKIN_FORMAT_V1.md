# VFSkin v1 — Skin Asset Format

Status: proposed implementation contract  
Version: 1.0.0  
Applies to: realistic and anime avatar variants

## 1. Purpose

VFSkin is the canonical, style-aware skin asset package used by VRM Fashion. It separates skin textures and material parameters from a particular source application. A VFSkin package is **not automatically portable across arbitrary meshes**: its UV layout and body profile must match the target mesh, or a validated surface-transfer map must be supplied.

## 2. Package layout

```text
<asset-id>/
  skin.json
  textures/
    face_basecolor.png
    body_basecolor.png
    face_normal.png              # optional
    body_normal.png              # optional
    face_roughness.png           # optional
    body_roughness.png           # optional
    face_ao.png                  # optional
    body_ao.png                  # optional
    makeup_overlay.png           # optional, alpha
    detail_overlay.png           # optional, alpha
  previews/
    front.png                    # optional, generated preview
  LICENSES/
    LICENSE.txt
    ATTRIBUTION.txt              # required when license requires attribution
```

Original source files may be retained in a separate source archive only when their license permits redistribution. Generated derivatives must retain source lineage in the manifest.

## 3. Required identity and compatibility

Every package declares:
- `assetId`, `schemaVersion`, `displayName`, `style` (`realistic`, `anime`, or `shared`).
- `bodyProfileId` and version; `uvProfileId` and version.
- `coverage`: face, neck, torso, arms, hands, legs, feet.
- `textureSet` with explicit file, dimensions, channel, and color-space metadata.
- `materialWorkflow`: `pbr-metallic-roughness`, `mtoon`, or `unlit`.
- Complete provenance and license fields for every source asset.

Use `style: shared` only if the same texture and material behavior have been validated for both styles. Usually realistic and anime skins should be separate variants.

## 4. Texture conventions

- Base color: PNG or WebP, RGB/RGBA, sRGB. Do not bake lighting or directional shadows into a reusable base-color map unless the asset is explicitly marked as stylized/baked.
- Normal: PNG, tangent-space, linear data; declare OpenGL (+Y) or DirectX (-Y) convention.
- Roughness and AO: grayscale, linear data. Define channel packing explicitly; never infer it from filenames.
- Makeup/detail overlays: RGBA, sRGB for color overlays; alpha is opacity. The overlay UV profile must match the target surface.
- Default authoring target: 2048 px per texture dimension. 4096 px is an optional high-resolution tier. Runtime may generate 1024/2048 device variants. Do not upscale low-resolution sources and label them as native high resolution.
- Face and body may be separate images or one atlas. The manifest must declare the arrangement and UV profile.

## 5. UV and surface-transfer rules

A UV profile identifies the exact mesh topology/UV set, not just an image size. It includes:
- UV set name and index;
- coordinate origin and orientation;
- tile/wrap policy;
- face/body region masks and seam definitions;
- mesh/body profile ID and version.

Direct application is permitted only when source and target UV profiles are identical and verified. Otherwise the asset must pass through a surface-transfer adapter using source and target meshes plus a validated correspondence map (barycentric surface coordinates or equivalent). Image resizing, mirroring, or atlas cropping alone is not UV conversion.

Neck seam validation must compare color and tangent-space detail across the head/torso boundary. Hand, wrist, ankle, and foot coverage must be explicitly declared; missing regions must not silently inherit unrelated pixels.

## 6. Material behavior

- Realistic style normally maps to glTF metallic-roughness/PBR.
- Anime style normally maps to VRM MToon; toon shading parameters belong to the material preset, not the skin image.
- Skin color adjustment should be a non-destructive tint layer or shader parameter. Preserve the source base map.
- Do not use the same roughness/normal assumptions for every skin. Missing maps are represented as absent and use documented material defaults.

## 7. License and redistribution gate

A VFSkin package may enter the distributable library only when the exact source file and all included components have a verified redistribution grant compatible with the project's current non-commercial distribution.

Required provenance: creator, source URL, exact license identifier/version, license URL or written permission, attribution text, retrieval date, original filename, and SHA-256. Record whether modification/adaptation is allowed. A non-commercial label on the project does not override ND restrictions, platform terms, or creator-specific no-redistribution clauses.

Curation states:
1. `HOLD_FOR_LICENSE_REVIEW`
2. `READY_FOR_TECHNICAL_REVIEW`
3. `TECHNICALLY_VALIDATED`
4. `PUBLISHED`

Only `PUBLISHED` assets may appear in the bundled template library. Keep code licenses and graphical-asset licenses separate.

## 8. Validation checklist

- [ ] Provenance and exact license reviewed.
- [ ] Redistribution and modification rights recorded.
- [ ] All required texture files exist and match declared dimensions/channels.
- [ ] UV/body profile is known and versioned.
- [ ] Face, neck, torso, limbs, hands, and feet coverage checked.
- [ ] No visible head/torso or wrist/ankle seam at neutral lighting.
- [ ] Correct color-space and normal-map conventions verified.
- [ ] Tested on the declared base body and at supported morph extremes.
- [ ] VRM preview tested in both the editor and an independent VRM viewer.
- [ ] SHA-256 hashes and attribution notices generated.

## 9. Validator implementation status

The current command-line validator is an initial safety/metadata gate, not a complete image decoder or a replacement for JSON Schema validation. It currently accepts PNG only and checks the file signature, IHDR dimensions, and channel count. It does not yet verify compressed pixel data, CRCs, color profiles, UV alignment, seams, or rendered material behavior. WebP support remains specified as a format capability but is not accepted by the current validator.

## 10. Non-goals for v1

VFSkin v1 does not promise automatic conversion between unrelated topologies, automatic anatomical reconstruction from a single image, or compatibility with every third-party VRM. Such conversion requires a separately validated mesh/UV adapter.
