#!/usr/bin/env python3
"""Parse MakeHuman/MPFB MHCLO metadata and vertex fitting maps safely.

This parser collects technical/provenance evidence only. A license string inside
an MHCLO file is an unverified declaration and never grants publication status.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from pathlib import Path, PureWindowsPath

MAX_FILE_BYTES = 64 * 1024 * 1024
MAX_VERTEX_MAPPINGS = 2_000_000
MAX_DELETE_VERTICES = 2_000_000
LICENSE_LINE = re.compile(r"^\s*#\s*license\s*[:=]?\s*(.*?)\s*$", re.IGNORECASE)
AUTHOR_LINE = re.compile(r"^\s*#\s*author\s*[:=]?\s*(.*?)\s*$", re.IGNORECASE)
DESCRIPTION_LINE = re.compile(r"^\s*#\s*description\s*[:=]?\s*(.*?)\s*$", re.IGNORECASE)


class MhcloError(ValueError):
    """Raised when an MHCLO file is malformed or references unsafe paths."""


def _license_declaration(raw: str | None) -> tuple[str | None, str]:
    if not raw:
        return None, "HOLD_FOR_LICENSE_REVIEW"
    normalized = re.sub(r"[\s_]+", "-", raw.strip().upper())
    normalized = re.sub(r"-+", "-", normalized)
    if normalized in {"CC0", "CC-0", "CC0-1.0", "CC-0-1.0"}:
        return "CC0-1.0", "DECLARED_UNVERIFIED"
    if normalized in {"CC-BY", "CC-BY-4.0", "CC-BY-3.0", "CC-BY-2.0"}:
        return normalized, "DECLARED_UNVERIFIED"
    if normalized.startswith("CC-BY-NC") or normalized.startswith("CC-BY-SA"):
        return normalized, "HOLD_FOR_LICENSE_REVIEW"
    return raw.strip(), "HOLD_FOR_LICENSE_REVIEW"


def _safe_reference(root: Path, raw_path: str, field: str) -> dict:
    if not raw_path or not raw_path.strip():
        raise MhcloError(f"{field} path is empty")
    if "\\" in raw_path:
        raise MhcloError(f"{field} path must use forward slashes: {raw_path}")
    win_path = PureWindowsPath(raw_path)
    relative = Path(raw_path)
    if relative.is_absolute() or win_path.is_absolute() or win_path.drive:
        raise MhcloError(f"{field} path must be relative: {raw_path}")
    if ".." in relative.parts:
        raise MhcloError(f"{field} path traversal is forbidden: {raw_path}")

    resolved_root = root.resolve(strict=True)
    candidate = root / relative
    cursor = root
    for part in relative.parts:
        cursor = cursor / part
        if cursor.is_symlink():
            raise MhcloError(f"{field} path contains a symlink: {raw_path}")
    resolved = candidate.resolve(strict=True)
    try:
        resolved.relative_to(resolved_root)
    except ValueError as exc:
        raise MhcloError(f"{field} path escapes the package directory: {raw_path}") from exc
    if not resolved.is_file():
        raise MhcloError(f"{field} path is not a file: {raw_path}")
    return {
        "declaredPath": raw_path,
        "resolvedName": resolved.relative_to(resolved_root).as_posix(),
        "sizeBytes": resolved.stat().st_size,
    }


def _parse_delete_indices(tokens: list[str]) -> list[int]:
    result = []
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if token == "-":
            raise MhcloError("delete_verts range is missing its start index")
        try:
            start = int(token)
        except ValueError as exc:
            raise MhcloError(f"invalid delete_verts token: {token}") from exc
        if start < 0:
            raise MhcloError("delete_verts indices must be non-negative")
        if index + 1 < len(tokens) and tokens[index + 1] == "-":
            if index + 2 >= len(tokens):
                raise MhcloError("delete_verts range is missing its end index")
            try:
                end = int(tokens[index + 2])
            except ValueError as exc:
                raise MhcloError("delete_verts range end must be an integer") from exc
            if end < start:
                raise MhcloError("delete_verts range end precedes its start")
            if end - start + 1 > MAX_DELETE_VERTICES or len(result) + end - start + 1 > MAX_DELETE_VERTICES:
                raise MhcloError("delete_verts exceeds the safety limit")
            result.extend(range(start, end + 1))
            index += 3
        else:
            result.append(start)
            if len(result) > MAX_DELETE_VERTICES:
                raise MhcloError("delete_verts exceeds the safety limit")
            index += 1
    return result


def parse_mhclo(path: Path) -> dict:
    input_path = Path(path)
    if input_path.is_symlink():
        raise MhcloError("MHCLO source file must not be a symlink")
    source = input_path.resolve(strict=True)
    if source.suffix.lower() != ".mhclo":
        raise MhcloError("input file must have a .mhclo extension")
    if source.stat().st_size > MAX_FILE_BYTES:
        raise MhcloError(f"MHCLO exceeds the {MAX_FILE_BYTES}-byte safety limit")

    try:
        lines = source.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError as exc:
        raise MhcloError("MHCLO must be UTF-8 text") from exc

    metadata = {
        "name": None,
        "uuid": None,
        "description": None,
        "author": None,
        "licenseRaw": None,
        "licenseCommentLines": [],
        "objFile": None,
        "materialFile": None,
        "vertexBoneWeightsFile": None,
        "tags": [],
        "scaleReferences": {},
        "zDepth": 50,
    }
    mappings = []
    delete_indices = []
    section = None

    for line_number, raw_line in enumerate(lines, start=1):
        stripped = raw_line.strip()
        if not stripped:
            section = None
            continue

        if stripped.startswith("#"):
            if re.search(r"license|copyright|CC0|CC[- ]?BY|AGPL", raw_line, re.IGNORECASE):
                metadata["licenseCommentLines"].append(stripped)
            match = LICENSE_LINE.match(raw_line)
            if match:
                metadata["licenseRaw"] = match.group(1).strip()
            match = AUTHOR_LINE.match(raw_line)
            if match:
                metadata["author"] = match.group(1).strip()
            match = DESCRIPTION_LINE.match(raw_line)
            if match:
                metadata["description"] = match.group(1).strip()
            continue

        parts = stripped.split()
        key = parts[0].lower()

        if key == "material" and len(parts) >= 2:
            metadata["materialFile"] = parts[1]
            continue
        if key.startswith("vertexboneweights") and len(parts) >= 2:
            metadata["vertexBoneWeightsFile"] = parts[1]
            continue

        if section == "verts":
            try:
                numeric = [float(value) for value in parts[:9]]
            except ValueError:
                section = None
                # MHCLO section terminators are discarded, not reinterpreted.
                continue
            if len(numeric) == 1:
                if not math.isfinite(numeric[0]):
                    raise MhcloError(f"line {line_number}: exact vertex index must be finite")
                base_index = int(numeric[0])
                if numeric[0] != base_index or base_index < 0:
                    raise MhcloError(f"line {line_number}: exact vertex index must be a non-negative integer")
                mapping = {
                    "clothingVertex": len(mappings),
                    "baseVertices": [base_index],
                    "weights": [1.0, 0.0, 0.0],
                    "offset": [0.0, 0.0, 0.0],
                    "matchType": "exact",
                }
            elif len(numeric) >= 9:
                if any(not math.isfinite(value) for value in numeric[:9]):
                    raise MhcloError(f"line {line_number}: vertex mapping contains non-finite values")
                base_vertices = [int(value) for value in numeric[:3]]
                if any(value < 0 or numeric[i] != base_vertices[i] for i, value in enumerate(numeric[:3])):
                    raise MhcloError(f"line {line_number}: base vertex indices must be non-negative integers")
                weights = numeric[3:6]
                offset_raw = numeric[6:9]
                if any(weight < 0 for weight in weights) or not math.isclose(sum(weights), 1.0, abs_tol=1e-4):
                    raise MhcloError(f"line {line_number}: barycentric weights must be non-negative and sum to 1")
                # MakeHuman stores offsets in Y-up/Z-depth; convert to Blender Z-up.
                offset = [offset_raw[0], -offset_raw[2], offset_raw[1]]
                mapping = {
                    "clothingVertex": len(mappings),
                    "baseVertices": base_vertices,
                    "weights": weights,
                    "offset": offset,
                    "matchType": "barycentric",
                }
            else:
                raise MhcloError(f"line {line_number}: vertex mapping needs 1 or at least 9 values")
            mappings.append(mapping)
            if len(mappings) > MAX_VERTEX_MAPPINGS:
                raise MhcloError("MHCLO exceeds the vertex mapping safety limit")
            continue

        if section == "delete_verts":
            if not re.fullmatch(r"[0-9\s-]+", stripped):
                section = None
                continue
            delete_indices.extend(_parse_delete_indices(parts))
            continue

        if key == "verts":
            section = "verts"
            continue
        if key == "delete_verts":
            section = "delete_verts"
            continue
        if key == "obj_file" and len(parts) >= 2:
            metadata["objFile"] = parts[1]
        elif key == "material" and len(parts) >= 2:
            metadata["materialFile"] = parts[1]
        elif key == "name" and len(parts) >= 2:
            metadata["name"] = " ".join(parts[1:])
        elif key == "uuid" and len(parts) >= 2:
            metadata["uuid"] = parts[1]
        elif key == "tag" and len(parts) >= 2:
            metadata["tags"].append(parts[1].lower())
        elif key == "z_depth" and len(parts) >= 2:
            try:
                metadata["zDepth"] = int(parts[1])
            except ValueError as exc:
                raise MhcloError(f"line {line_number}: z_depth must be an integer") from exc
        elif key in {"x_scale", "y_scale", "z_scale"} and len(parts) >= 4:
            try:
                metadata["scaleReferences"][key] = [int(parts[1]), int(parts[2]), float(parts[3])]
            except ValueError as exc:
                raise MhcloError(f"line {line_number}: invalid {key} reference") from exc

    if not metadata["objFile"]:
        raise MhcloError("required obj_file declaration is missing")

    obj_reference = _safe_reference(source.parent, metadata["objFile"], "obj_file")
    material_reference = None
    if metadata["materialFile"]:
        material_reference = _safe_reference(source.parent, metadata["materialFile"], "material")
    weights_reference = None
    if metadata["vertexBoneWeightsFile"]:
        # The MHCLO field is informational/inert in MPFB; actual MHW discovery
        # follows a filename convention. Preserve the declaration without
        # treating it as the authoritative file path.
        weights_reference = {
            "declaredPath": metadata["vertexBoneWeightsFile"],
            "resolution": "MPFB_DERIVES_FILENAME_BY_CONVENTION",
        }

    license_id, license_status = _license_declaration(metadata["licenseRaw"])
    unique_delete_indices = sorted(set(delete_indices))
    return {
        "schemaVersion": "1.0.0",
        "sourceFile": source.name,
        "sourceSha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "metadata": metadata,
        "references": {
            "obj": obj_reference,
            "material": material_reference,
            "vertexBoneWeights": weights_reference,
        },
        "vertexMappingCount": len(mappings),
        "vertexMappings": mappings,
        "deleteVertexCount": len(unique_delete_indices),
        "deleteVertexIndices": unique_delete_indices,
        "licenseReview": {
            "declaredLicense": license_id,
            "rawDeclaration": metadata["licenseRaw"],
            "status": license_status,
            "note": "An in-file license declaration is unverified; confirm the official pack/item record and sidecar before redistribution.",
        },
        "validationStatus": "TECHNICAL_EVIDENCE_COLLECTED_REQUIRES_REVIEW",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    report = parse_mhclo(args.source)
    rendered = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    import sys
    print(
        f"Parsed {report['vertexMappingCount']} vertex mappings; "
        f"{report['deleteVertexCount']} deleted base vertices.",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
