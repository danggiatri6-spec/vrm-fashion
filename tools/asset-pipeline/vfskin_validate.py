#!/usr/bin/env python3
"""Validate a VFSkin v1 package without third-party dependencies.

The validator checks package structure, safe texture paths, PNG headers and
provenance gates. It never upgrades an asset to TECHNICALLY_VALIDATED/PUBLISHED;
those states require separate human review.
"""
from __future__ import annotations

import argparse
import json
import re
import struct
from urllib.parse import urlparse
import sys
from pathlib import Path, PureWindowsPath
from typing import Any

try:
    from asset_pipeline import license_status
except ImportError:  # package-style import
    from .asset_pipeline import license_status

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
SUPPORTED_SCHEMA = "1.0.0"
REQUIRED_COVERAGE = {"face", "neck", "torso", "arms", "hands", "legs", "feet"}
REQUIRED_BASECOLORS = {"face-basecolor", "body-basecolor"}
CHANNELS = {"R": 1, "RGB": 3, "RGBA": 4}


class ValidationError(Exception):
    pass


def _safe_texture_path(package_root: Path, relative_name: str) -> Path:
    if not isinstance(relative_name, str) or not relative_name.strip():
        raise ValidationError("texture file path must be a non-empty string")
    win_path = PureWindowsPath(relative_name)
    rel = Path(relative_name)
    if rel.is_absolute() or win_path.is_absolute() or win_path.drive:
        raise ValidationError(f"absolute texture path is forbidden: {relative_name}")
    if ".." in rel.parts or "\\" in relative_name:
        raise ValidationError(f"unsafe texture path: {relative_name}")
    root = package_root.resolve()
    candidate = (root / rel).resolve()
    try:
        candidate.relative_to(root)
    except ValueError as exc:
        raise ValidationError(f"texture path escapes package directory: {relative_name}") from exc
    return candidate


def _read_png_header(path: Path) -> tuple[int, int, int]:
    with path.open("rb") as stream:
        header = stream.read(29)
    if len(header) < 29 or header[:8] != PNG_SIGNATURE:
        raise ValidationError(f"not a supported PNG (signature/IHDR missing): {path.name}")
    ihdr_length = struct.unpack(">I", header[8:12])[0]
    if ihdr_length != 13 or header[12:16] != b"IHDR":
        raise ValidationError(f"invalid PNG IHDR: {path.name}")
    width, height = struct.unpack(">II", header[16:24])
    bit_depth, color_type, compression, filtering, interlace = header[24:29]
    if width < 1 or height < 1:
        raise ValidationError(f"invalid PNG dimensions: {path.name}")
    if compression != 0 or filtering != 0 or interlace not in (0, 1):
        raise ValidationError(f"unsupported PNG header settings: {path.name}")
    channel_count = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
    if channel_count is None:
        raise ValidationError(f"unsupported PNG color type {color_type}: {path.name}")
    if bit_depth not in (1, 2, 4, 8, 16):
        raise ValidationError(f"invalid PNG bit depth: {path.name}")
    return width, height, channel_count


def validate_package(package_root: Path) -> dict[str, Any]:
    root = package_root.resolve()
    manifest_path = root / "skin.json"
    issues: list[str] = []
    warnings: list[str] = []
    if not manifest_path.is_file():
        return {"valid": False, "issues": ["skin.json is missing"], "warnings": [],
                "effectiveStatus": "HOLD_FOR_LICENSE_REVIEW"}

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"valid": False, "issues": [f"cannot read skin.json: {exc}"],
                "warnings": [], "effectiveStatus": "HOLD_FOR_LICENSE_REVIEW"}

    if not isinstance(manifest, dict):
        return {"valid": False, "issues": ["skin.json root must be an object"],
                "warnings": [], "effectiveStatus": "HOLD_FOR_LICENSE_REVIEW"}

    allowed_top = {
        "schemaVersion", "assetId", "displayName", "style", "bodyProfileId",
        "bodyProfileVersion", "uvProfileId", "uvProfileVersion", "coverage",
        "materialWorkflow", "normalConvention", "atlasLayout", "textures",
        "provenance", "curationStatus", "preview"
    }
    unknown_top = set(manifest) - allowed_top
    if unknown_top:
        issues.append("unknown top-level field(s): " + ", ".join(sorted(unknown_top)))
    if manifest.get("schemaVersion") != SUPPORTED_SCHEMA:
        issues.append(f"schemaVersion must be {SUPPORTED_SCHEMA}")
    if manifest.get("style") not in {"realistic", "anime", "shared"}:
        issues.append("style must be realistic, anime or shared")
    if manifest.get("materialWorkflow") not in {"pbr-metallic-roughness", "mtoon", "unlit"}:
        issues.append("materialWorkflow is missing or invalid")
    if "normalConvention" in manifest and manifest["normalConvention"] not in {"opengl-y-plus", "directx-y-minus"}:
        issues.append("normalConvention is invalid")
    if "atlasLayout" in manifest and manifest["atlasLayout"] not in {"separate-face-body", "single-atlas"}:
        issues.append("atlasLayout is invalid")
    if "preview" in manifest and not isinstance(manifest["preview"], str):
        issues.append("preview must be a string")
    asset_id = manifest.get("assetId")
    if isinstance(asset_id, str) and not re.fullmatch(r"[a-z0-9][a-z0-9-]*", asset_id):
        issues.append("assetId must use lowercase letters, digits and hyphens")
    for field in ("assetId", "displayName", "style", "bodyProfileId",
                  "bodyProfileVersion", "uvProfileId", "uvProfileVersion"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            issues.append(f"missing or invalid required field: {field}")

    coverage = manifest.get("coverage")
    if (not isinstance(coverage, list)
            or not all(isinstance(item, str) for item in coverage)
            or not REQUIRED_COVERAGE.issubset(set(coverage))):
        issues.append("coverage must include face, neck, torso, arms, hands, legs and feet")

    textures = manifest.get("textures")
    seen_files: set[str] = set()
    seen_roles: set[str] = set()
    if not isinstance(textures, list) or not textures:
        issues.append("textures must be a non-empty array")
        textures = []
    for index, texture in enumerate(textures):
        prefix = f"textures[{index}]"
        if not isinstance(texture, dict):
            issues.append(f"{prefix} must be an object")
            continue
        allowed_texture_keys = {"role", "file", "width", "height", "channels", "colorSpace", "alphaMeaning"}
        unknown_texture_keys = set(texture) - allowed_texture_keys
        if unknown_texture_keys:
            issues.append(f"{prefix} has unknown field(s): " + ", ".join(sorted(unknown_texture_keys)))
        required_texture_keys = {"role", "file", "width", "height", "channels", "colorSpace"}
        missing_texture_keys = required_texture_keys - set(texture)
        if missing_texture_keys:
            issues.append(f"{prefix} missing field(s): " + ", ".join(sorted(missing_texture_keys)))
        role, filename = texture.get("role"), texture.get("file")
        if not isinstance(role, str) or not isinstance(filename, str):
            issues.append(f"{prefix} requires string role and file")
            continue
        if role not in {"face-basecolor", "body-basecolor", "face-normal", "body-normal",
                        "face-roughness", "body-roughness", "face-ao", "body-ao",
                        "makeup-overlay", "detail-overlay"}:
            issues.append(f"{prefix} has unsupported role: {role}")
        if texture.get("colorSpace") not in {"sRGB", "linear"}:
            issues.append(f"{prefix} has invalid colorSpace")
        for dimension in ("width", "height"):
            if type(texture.get(dimension)) is not int or texture[dimension] < 1:
                issues.append(f"{prefix} {dimension} must be a positive integer")
        if role in seen_roles:
            issues.append(f"duplicate texture role: {role}")
        seen_roles.add(role)
        if filename in seen_files:
            issues.append(f"duplicate texture file: {filename}")
        seen_files.add(filename)
        try:
            path = _safe_texture_path(root, filename)
            if not path.is_file():
                raise ValidationError(f"texture file does not exist: {filename}")
            if path.suffix.lower() != ".png":
                raise ValidationError(f"only PNG textures are supported in VFSkin validator v1: {filename}")
            width, height, channel_count = _read_png_header(path)
            if texture.get("width") != width or texture.get("height") != height:
                raise ValidationError(
                    f"{filename}: manifest dimensions {texture.get('width')}x{texture.get('height')} "
                    f"do not match PNG {width}x{height}"
                )
            declared_channels = texture.get("channels")
            if declared_channels not in CHANNELS or CHANNELS[declared_channels] != channel_count:
                raise ValidationError(
                    f"{filename}: declared channels {declared_channels!r} do not match PNG channel count {channel_count}"
                )
        except (OSError, ValidationError) as exc:
            issues.append(f"{prefix}: {exc}")

    missing_roles = REQUIRED_BASECOLORS - seen_roles
    if missing_roles:
        issues.append("missing required basecolor texture role(s): " + ", ".join(sorted(missing_roles)))

    provenance = manifest.get("provenance")
    license_states: list[str] = []
    if not isinstance(provenance, list) or not provenance:
        issues.append("provenance must be a non-empty array")
        provenance = []
    for index, record in enumerate(provenance):
        if not isinstance(record, dict):
            issues.append(f"provenance[{index}] must be an object")
            license_states.append("HOLD_FOR_LICENSE_REVIEW")
            continue
        required_provenance = {"creator", "sourceUrl", "licenseId", "licenseUrl", "retrievedAt",
                               "originalFilename", "sha256", "modificationAllowed", "redistributionAllowed"}
        missing_provenance = required_provenance - set(record)
        if missing_provenance:
            issues.append(f"provenance[{index}] missing field(s): " + ", ".join(sorted(missing_provenance)))
        for url_field in ("sourceUrl", "licenseUrl"):
            parsed = urlparse(str(record.get(url_field, "")))
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                issues.append(f"provenance[{index}] has invalid {url_field}")
        if not re.fullmatch(r"[a-f0-9]{64}", str(record.get("sha256", ""))):
            issues.append(f"provenance[{index}] sha256 must be 64 lowercase hexadecimal characters")
        if not isinstance(record.get("modificationAllowed"), bool) or not isinstance(record.get("redistributionAllowed"), bool):
            issues.append(f"provenance[{index}] permission flags must be booleans")
        if str(record.get("creator", "")).startswith("REPLACE_") or str(record.get("originalFilename", "")).startswith("REPLACE_"):
            warnings.append(f"provenance[{index}] contains placeholder metadata")
        try:
            license_states.append(license_status({
                **record,
                "projectUse": "non-commercial"
            }))
        except (TypeError, ValueError) as exc:
            issues.append(f"provenance[{index}] license metadata invalid: {exc}")
            license_states.append("HOLD_FOR_LICENSE_REVIEW")

    requested_status = manifest.get("curationStatus")
    if requested_status not in {
        "HOLD_FOR_LICENSE_REVIEW", "READY_FOR_TECHNICAL_REVIEW",
        "TECHNICALLY_VALIDATED", "PUBLISHED"
    }:
        issues.append("curationStatus is missing or invalid")

    if (not license_states or "HOLD_FOR_LICENSE_REVIEW" in license_states
            or requested_status == "HOLD_FOR_LICENSE_REVIEW"):
        effective_status = "HOLD_FOR_LICENSE_REVIEW"
    else:
        effective_status = "READY_FOR_TECHNICAL_REVIEW"
    if requested_status in {"TECHNICALLY_VALIDATED", "PUBLISHED"}:
        warnings.append("validator does not grant TECHNICALLY_VALIDATED or PUBLISHED; human review is required")
    if issues:
        effective_status = "HOLD_FOR_LICENSE_REVIEW"

    passed_gate = not issues and effective_status == "READY_FOR_TECHNICAL_REVIEW"
    return {
        "valid": passed_gate,
        "assetId": manifest.get("assetId"),
        "issues": issues,
        "warnings": warnings,
        "licenseStates": license_states,
        "effectiveStatus": effective_status
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="directory containing skin.json")
    parser.add_argument("--json", action="store_true", help="print machine-readable JSON")
    args = parser.parse_args()
    result = validate_package(args.package)
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"VFSkin valid: {result['valid']}")
        print(f"Effective status: {result['effectiveStatus']}")
        for issue in result["issues"]:
            print(f"ERROR: {issue}", file=sys.stderr)
        for warning in result["warnings"]:
            print(f"WARNING: {warning}")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
