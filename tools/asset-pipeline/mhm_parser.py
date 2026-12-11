#!/usr/bin/env python3
"""Parse MakeHuman MHM character recipes without resolving external assets.

An MHM is a recipe, not a self-contained avatar package. Asset references must
be resolved against a separately acquired and license-reviewed asset library.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path, PureWindowsPath

MAX_FILE_BYTES = 16 * 1024 * 1024
ASSET_DIRECTIVES = {
    "eyes", "eyebrows", "eyelashes", "teeth", "tongue", "hair", "bodypart",
    "bodyparts", "proxy", "clothes",
}


class MhmError(ValueError):
    """Raised when an MHM recipe is malformed or unsafe."""


def _safe_asset_reference(value: str, field: str) -> str:
    if not value or "\\" in value:
        raise MhmError(f"{field} must be a non-empty relative path using forward slashes")
    path = Path(value)
    win_path = PureWindowsPath(value)
    if path.is_absolute() or win_path.is_absolute() or win_path.drive or ".." in path.parts:
        raise MhmError(f"{field} must not be absolute or contain path traversal: {value}")
    return path.as_posix()


def _parse_bool(value: str, field: str, line_number: int) -> bool:
    lowered = value.lower()
    if lowered in {"true", "1"}:
        return True
    if lowered in {"false", "0"}:
        return False
    raise MhmError(f"line {line_number}: {field} must be true/false")


def parse_mhm(path: Path) -> dict:
    source = Path(path)
    if source.is_symlink():
        raise MhmError("MHM source file must not be a symlink")
    source = source.resolve(strict=True)
    if source.suffix.lower() != ".mhm":
        raise MhmError("input file must have a .mhm extension")
    if source.stat().st_size > MAX_FILE_BYTES:
        raise MhmError(f"MHM exceeds the {MAX_FILE_BYTES}-byte safety limit")
    try:
        lines = source.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError as exc:
        raise MhmError("MHM must be UTF-8 text") from exc

    result = {
        "version": None,
        "name": source.stem,
        "modifiers": {},
        "assetReferences": [],
        "skeleton": None,
        "skinMaterial": None,
        "clothesHideFaces": None,
        "subdivide": None,
        "camera": None,
        "unknownDirectives": [],
    }
    issues = []

    for line_number, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = stripped.split()
        directive = parts[0]

        if directive == "version" and len(parts) >= 2:
            result["version"] = parts[1]
        elif directive == "name" and len(parts) >= 2:
            result["name"] = " ".join(parts[1:])
        elif directive == "modifier":
            if len(parts) != 3:
                raise MhmError(f"line {line_number}: modifier requires a key and numeric value")
            try:
                value = float(parts[2])
            except ValueError as exc:
                raise MhmError(f"line {line_number}: modifier value must be numeric") from exc
            if not math.isfinite(value):
                raise MhmError(f"line {line_number}: modifier value must be finite")
            result["modifiers"][parts[1]] = value
        elif directive in ASSET_DIRECTIVES:
            if len(parts) < 2:
                raise MhmError(f"line {line_number}: {directive} requires an asset name")
            result["assetReferences"].append({
                "type": directive,
                "assetName": parts[1],
                "uuid": parts[2] if len(parts) >= 3 else None,
                "extraFields": parts[3:],
                "line": line_number,
                "resolutionStatus": "REQUIRES_ASSET_LIBRARY_LOOKUP",
            })
        elif directive == "skeleton" and len(parts) >= 2:
            result["skeleton"] = _safe_asset_reference(parts[1], "skeleton")
        elif directive.lower() == "skinmaterial" and len(parts) >= 2:
            result["skinMaterial"] = _safe_asset_reference(parts[1], "skinMaterial")
        elif directive.lower() == "clotheshidefaces" and len(parts) >= 2:
            result["clothesHideFaces"] = _parse_bool(parts[1], directive, line_number)
        elif directive.lower() == "subdivide" and len(parts) >= 2:
            result["subdivide"] = _parse_bool(parts[1], directive, line_number)
        elif directive == "camera":
            try:
                values = [float(value) for value in parts[1:]]
            except ValueError as exc:
                raise MhmError(f"line {line_number}: camera values must be numeric") from exc
            if any(not math.isfinite(value) for value in values):
                raise MhmError(f"line {line_number}: camera values must be finite")
            result["camera"] = values
        else:
            result["unknownDirectives"].append({
                "line": line_number,
                "directive": directive,
                "raw": stripped,
            })

    if result["skeleton"] is None:
        issues.append("skeleton reference is missing")
    if result["skinMaterial"] is None:
        issues.append("skinMaterial reference is missing")
    if not result["modifiers"]:
        issues.append("no body modifier values were found")

    result.update({
        "schemaVersion": "1.0.0",
        "sourceFile": source.name,
        "sourceSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "modifierCount": len(result["modifiers"]),
        "assetReferenceCount": len(result["assetReferences"]),
        "recipeCompleteness": "REQUIRES_ASSET_RESOLUTION" if issues else "RECIPE_FIELDS_PRESENT_REQUIRES_ASSET_RESOLUTION",
        "issues": issues,
        "validationStatus": "RECIPE_PARSED_NOT_A_SELF_CONTAINED_AVATAR",
        "limitations": [
            "MHM stores references to external body-part, clothing, skin and skeleton assets; it does not embed those assets.",
            "Asset names and UUIDs must be resolved against a separately acquired asset library.",
            "This parser does not establish topology, UV, morph, skin-weight, material, or license correctness.",
            "A parsed recipe is not canonical-avatar approval.",
        ],
    })
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = parse_mhm(args.source)
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
