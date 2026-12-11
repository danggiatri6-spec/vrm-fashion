# VRM Fashion Studio

A browser-based VRM avatar and fashion creation studio with realistic and anime workflows.

## Quick start

Requirements: Node.js 20+ and npm 10+.

```bash
npm install
npm run dev
```

Open the local Vite URL printed by the command.

## Monorepo commands

- `npm run dev` — start the web editor.
- `npm run build` — production-build the web editor.
- `npm run typecheck` — typecheck the app and TypeScript packages.
- `npm test` — run package unit tests.

The current web app is an early development scaffold. See [web prototype notes](docs/web-editor-prototype.md) for implemented behavior and limitations.

## Product and asset documentation

- [Architecture](docs/architecture.md)
- [Dual-style system](docs/dual-style-system.md)
- [Roadmap](docs/roadmap.md)
- [Resource catalog](docs/resource-catalog.md)
- [Canonical Avatar Standard v1](docs/CANONICAL_AVATAR_STANDARD_V1.md)
- [Realistic ↔ Anime Style Conversion v1](docs/realistic-to-anime-style-conversion.md)
- [Style conversion profile schema](assets/catalog/style-conversion-profile.schema.json)
- [Canonical Avatar candidate evaluation](docs/CANONICAL_AVATAR_CANDIDATES.md)
- [Canonical Avatar manifest schema](assets/catalog/canonical-avatar.schema.json)
- [VFSkin v1 skin asset format](docs/VFSKIN_FORMAT_V1.md)
- [VFSkin manifest schema](assets/catalog/vfskin.schema.json)
- [Asset pipeline](tools/asset-pipeline/README.md)

- [UV Region Mask Set v1](docs/UV_REGION_MASKS_V1.md)
- [UV region mask schema](assets/catalog/uv-region-mask.schema.json)

- [Skin system package](packages/skin-system/README.md)\n- [Skin overlay stack schema](assets/catalog/skin-overlay-stack.schema.json)
