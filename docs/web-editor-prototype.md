# Web Editor Prototype — Implementation Notes

## Scope of this increment

Create the first browser application surface for VRM Fashion Studio without overstating model-editing capabilities.

## Implemented source

- `apps/web`: Vite + React + TypeScript app scaffold.
- `AvatarViewport`: Three.js scene, camera, lighting, grid, responsive canvas sizing, orbit/zoom controls, VRM update loop, and local GLB/VRM loading via GLTFLoader and `@pixiv/three-vrm`.
- `App`: style selector, workspace navigation, Face/Body control rendering from `@vrm-fashion/editor-model`, parameter state, workspace reset, and model inspector.
- UI stylesheet: desktop three-column editor and narrow-screen stacked layout.

## Explicit limitations

- Semantic controls currently update editor parameter state only. The imported model does not deform because no real asset-bound morph profiles have been authored and validated.
- Project save/load, persistent recipe storage, undo/redo UI, orbit controls, animation controls, clothing/skin/hair editing, asset library, and VRM export are not implemented.
- No bundled avatar or wearable binary assets are included by this change.
- Dependencies have been declared, but install, build, typecheck, and browser smoke tests have not been executed.

## Next implementation tasks

1. Install dependencies and resolve any TypeScript/API compatibility issues.
2. Add a project recipe store and save/load JSON.
3. Add orbit controls, model reset framing, and VRM animation update loop.
4. Author actual morph profiles against one redistributable realistic and one anime base mesh.
5. Connect Face/Body sliders to `applyMorphValues` only when a compatible profile is validated.
6. Add automated browser smoke tests and export validation.
