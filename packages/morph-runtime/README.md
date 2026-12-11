# Morph Runtime

This package currently defines a dependency-light TypeScript adapter contract and value-history utility.

## Integration

A Three.js mesh exposes the two fields required by the adapter:

- `morphTargetDictionary`
- `morphTargetInfluences`

Pass those fields as a `MorphTargetHost`, together with the selected style/body-specific Morph Profile and a complete semantic value snapshot.

`applyMorphValues` resets only the targets owned by the selected profile before applying the new snapshot. This prevents cumulative drift while leaving unrelated VRM expression targets untouched.

`MorphHistory` provides immutable snapshots for slider changes, reset, undo, and redo. For a slider drag, call `beginEdit()` once, call `preview()` for pointer updates, then call `commitEdit()` on release. Call `cancelEdit()` to revert a cancelled gesture. This makes a full drag one undo step rather than one entry per rendered frame.

## Important limitations

- This is an initial runtime utility, not a complete React editor or VRM exporter.
- Morph target names and control ranges must come from a validated profile for the exact mesh topology.
- Missing targets are reported; they are never silently substituted.
- Procedural vertex deformation, garment fitting, and expression conflict resolution are not implemented here.
- Runtime tests and browser integration are still required.

## Profile validation

Use `validateMorphProfile(profile)` before applying a profile. It checks schema version, style, unique semantic control IDs, finite and ordered ranges, in-range defaults, non-empty mappings, unique morph target ownership, and finite mapping weights. A valid profile is not proof that it matches a mesh: asset ID, topology fingerprint, and skeleton/body compatibility remain separate asset-pipeline checks.
