# VRM Fashion Studio — Web editor

## Start locally

From this directory:

```bash
npm install
npm run dev
```

Open the Vite URL printed in the terminal (normally `http://localhost:5173`).

## Current prototype

- React + TypeScript + Vite application shell.
- Realistic / Anime style selector and shared workspace navigation.
- Three.js viewport with local VRM / GLB / glTF file loading.
- Face and Body control panels generated from the semantic editor-model package.
- Parameter state and workspace reset for the current page session.

## Known limitations

- The current controls edit semantic parameter state only. No real mesh morph profile is bundled or connected, so the imported model's appearance does not yet change when a slider moves.
- Hair, Clothing, Library, and Export remain navigation placeholders.
- Skin workspace includes local 2D BaseColor preview, seven per-region grayscale PNG masks, opacity controls and mask-weighted anime stylization preview (smoothing, saturation, contrast and tonal levels). The original texture file is never overwritten; preview PNG export is diagnostic and may include the purple mask overlay.
- 3D UV-to-mesh projection, mesh-aware anatomical validation, seam inspection/repair, albedo recovery, editable skin layers, production MToon material authoring, VRM export and mobile performance tuning remain future work.
- The browser loads local files into memory; no server upload is performed by this prototype.

This is an implementation scaffold, not a production-ready editor.


## Avatar Recipe workflow

The editor can save the current character parameters in browser local storage, restore the last saved recipe at startup, and import/export a versioned JSON project. Realistic and anime parameter values are stored in separate variants. Model binaries are not included in the recipe file, and imported asset IDs are not yet resolved automatically.
