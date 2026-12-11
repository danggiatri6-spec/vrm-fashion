# Avatar Recipe

Versioned character-project data model for VRM Fashion Studio.

- Keeps realistic and anime morph values in separate style variants.
- Parses imported JSON defensively before updating editor state.
- Uses the repository's Avatar Recipe v1.0.0 shape.
- Does not embed model binaries; asset IDs remain references.
- Browser persistence is owned by the web app, not this package.

The parser validates the fields currently consumed by the editor. The JSON Schema remains the authoritative full interchange contract as the recipe grows.
