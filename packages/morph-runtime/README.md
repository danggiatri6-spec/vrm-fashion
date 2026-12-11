# Morph Runtime

This package currently defines a dependency-light TypeScript adapter contract and value-history utility.

## Integration

A Three.js mesh exposes the two fields required by the adapter:

- `morphTargetDictionary`
- `morphTargetInfluences`

Pass those fields as a `MorphTargetHost`, together with the selected style/body-specific Morph Profile and a complete semantic value snapshot.

`applyMorphValues` resets only the targets owned by the selected profile before applying the new snapshot. This prevents cumulative drift while leaving unrelated VRM expression targets untouched.

`MorphHistory` provides immutable snapshots for slider changes, reset, undo, and redo. The UI should coalesce high-frequency pointer updates before committing history entries; do not create one undo item per rendered frame.

## Important limitations

- This is an initial runtime utility, not a complete React editor or VRM exporter.
- Morph target names and control ranges must come from a validated profile for the exact mesh topology.
- Missing targets are reported; they are never silently substituted.
- Procedural vertex deformation, garment fitting, and expression conflict resolution are not implemented here.
- Runtime tests and browser integration are still required.
