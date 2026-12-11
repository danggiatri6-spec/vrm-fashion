# VRM Fashion Studio

A browser-based VRM avatar and fashion creation studio.

## Product goal

Create, customize, dress, and export humanoid avatars in VRM 1.0 / GLB formats. The editor is designed around a replaceable base body and independent skin, hair, clothing, and accessory assets.

## Core principles

- **Base body first:** a reusable humanoid body mesh, UV layout, materials, and skeleton.
- **Independent wearables:** hair, clothing, and accessories remain separate assets and can be equipped or removed without rebuilding the avatar.
- **Two visual styles:** realistic PBR and stylized/anime MToon pipelines share asset contracts where technically appropriate.
- **Web-first:** browser-based editing and preview; heavier asset authoring and retopology may use a Blender pipeline.
- **Interoperability:** prioritize VRM 1.0 and GLB export, with explicit validation of skeleton, materials, expressions, and spring bones.
- **License-aware reuse:** track code, model, texture, and sample-asset licenses independently.

## Planned workspaces

1. Avatar — body presets, proportions, rig, and identity.
2. Skin — realistic and stylized skin materials and texture editing.
3. Face — facial proportions, eyes, brows, mouth, and expressions.
4. Hair — hair meshes, styles, colors, and spring-bone setup.
5. Clothing — garments, fitting, material editing, and body occlusion.
6. Accessories — shoes, jewelry, glasses, hats, and props.
7. Export — VRM 1.0 / GLB validation and export.

## Architecture

See [docs/architecture.md](docs/architecture.md) and [docs/roadmap.md](docs/roadmap.md).

## Initial implementation strategy

Do not build a full parametric human generator from scratch in the first milestone. Evaluate and integrate suitable open-source components and asset pipelines, while keeping the application core independent of any one generator.

Candidate technologies include React, TypeScript, Three.js, `@pixiv/three-vrm`, Blender, MakeHuman/MPFB, and VRM MToon materials. These are candidates, not yet locked dependencies; verify current compatibility and licenses before adoption.

## License

The repository license and each third-party dependency or asset license must be reviewed before distribution. Do not assume that an open-source tool's code license also covers its bundled models, textures, or generated assets.
