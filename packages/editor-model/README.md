# @vrm-fashion/editor-model

A dependency-light semantic control catalog for the Face and Body workspaces.

## Boundary

The catalog defines stable, style-neutral control IDs such as `face.width`,
`eyes.spacing`, `body.height`, and `hips.width`. These are user-facing
intent identifiers, not Three.js morph target names.

Realistic and anime assets must each provide their own morph profile mapping
these IDs to authored mesh morph targets. This package deliberately does not
invent target names, assume identical mesh topology, or claim that a control
will deform a model until a compatible morph profile and asset are loaded.

## API

- `SEMANTIC_CONTROLS`: canonical control descriptors and grouping.
- `getControls(workspace)`: controls for Face or Body.
- `controlsForStyle(style, workspace)`: controls enabled by style capabilities.
- `normalizeControlValue(id, value)`: finite-value validation and range clamp.
- `normalizeControlValues(values)`: safe filtering/normalization for recipe data.
- `groupControls(controls)`: ordered grouping for UI panels.

## Verification

Run `npm install` then `npm test` and `npm run typecheck` from this package.
Tests are authored but have not yet been executed in the connected repository environment.
