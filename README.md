# VRM Fashion Studio

A browser-based VRM avatar and fashion creation studio with a curated, redistributable starter asset library.

## Product goal

Create, customize, dress, and export humanoid avatars in VRM 1.0 / GLB formats. The editor is designed around a replaceable base body and independent skin, hair, clothing, and accessory assets.

## The product includes both software and content

- Web avatar editor and 3D preview.
- Base human bodies, body proportions, UV templates, and humanoid rig presets.
- Realistic and stylized/anime skin and face presets.
- Hair, clothing, shoes, accessories, materials, and complete sample avatars.
- Import, conversion, validation, and VRM 1.0 / GLB export tools.
- A searchable asset browser with source and license metadata.

## Core principles

- **Base body first:** a reusable humanoid body mesh, UV layout, materials, and skeleton.
- **Independent wearables:** hair, clothing, and accessories remain separate assets and can be equipped or removed without rebuilding the avatar.
- **Two visual styles:** realistic PBR and stylized/anime MToon pipelines share asset contracts where technically appropriate.
- **Web-first:** browser-based editing and preview; heavier asset authoring and retopology may use a Blender pipeline.
- **Interoperability:** prioritize VRM 1.0 and GLB export, with explicit validation of skeleton, materials, expressions, and spring bones.
- **License-aware asset packs:** code, models, textures, and sample assets have separate provenance and license records.

## Asset library

See [docs/resource-catalog.md](docs/resource-catalog.md) and [assets/catalog/asset-packs.json](assets/catalog/asset-packs.json). The initial approved source candidates are MakeHuman/MPFB graphical assets and Poly Haven CC0 assets. Individual files still require curation, metadata, and compatibility validation before they are shipped.

## Workspaces

Avatar · Skin · Face · Hair · Clothing · Accessories · Asset Library · Export

## Architecture and roadmap

- [Architecture](docs/architecture.md)
- [Dual-style system specification](docs/dual-style-system.md)
- [Avatar Recipe schema](assets/catalog/avatar-recipe.schema.json)
- [Two-style character example](examples/avatar-recipes/two-style-character.example.json)
- [Roadmap](docs/roadmap.md)
- [Resource catalog](docs/resource-catalog.md)
- [VFSkin v1 skin asset format](docs/VFSKIN_FORMAT_V1.md)
- [VFSkin manifest schema](assets/catalog/vfskin.schema.json)
- [Development log](docs/development-log.md)
- [Architecture decision records](docs/decisions/README.md)
- [Development documentation workflow](docs/development-documentation.md)

## License

The repository license and each third-party dependency or asset license must be reviewed before distribution. Do not assume that an open-source tool's code license also covers its bundled models, textures, or generated assets.
