#!/usr/bin/env python3
"""Validate UV region mask packages; never certify anatomical semantics automatically."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path, PureWindowsPath
from typing import Any

from PIL import Image

REGIONS = {"face", "neck", "torso", "arms", "hands", "legs", "feet"}
MAX_PIXELS = 16_777_216  # 4096 x 4096 per mask


class UVMaskError(Exception):
    pass


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def safe_package_file(root: Path, name: Any) -> Path:
    if not isinstance(name, str) or not name.strip():
        raise UVMaskError("mask file must be a non-empty relative path")
    win = PureWindowsPath(name)
    rel = Path(name)
    if rel.is_absolute() or win.is_absolute() or win.drive or "\\" in name or ".." in rel.parts:
        raise UVMaskError(f"unsafe mask path: {name}")
    current = root
    for part in rel.parts:
        current = current / part
        if current.is_symlink():
            raise UVMaskError(f"symlink path component is forbidden: {name}")
    resolved = current.resolve()
    try:
        resolved.relative_to(root.resolve())
    except ValueError as exc:
        raise UVMaskError(f"mask path escapes package: {name}") from exc
    return resolved


def validate_package(package_root: Path) -> dict[str, Any]:
    root = package_root.resolve()
    issues: list[str] = []
    warnings: list[str] = []
    manifest_path = root / "uv-regions.json"
    if manifest_path.is_symlink() or not manifest_path.is_file():
        return {"valid": False, "issues": ["uv-regions.json is missing or is a symlink"],
                "warnings": [], "effectiveStatus": "HOLD_FOR_REVIEW"}
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {"valid": False, "issues": [f"cannot read uv-regions.json: {exc}"],
                "warnings": [], "effectiveStatus": "HOLD_FOR_REVIEW"}
    if not isinstance(manifest, dict):
        return {"valid": False, "issues": ["manifest root must be an object"],
                "warnings": [], "effectiveStatus": "HOLD_FOR_REVIEW"}

    allowed = {"schemaVersion", "maskSetId", "bodyProfileId", "bodyProfileVersion",
               "uvProfileId", "uvProfileVersion", "resolution", "channel",
               "maskValueSemantics", "overlapPolicy", "requiredRegions", "regions",
               "provenance", "reviewStatus"}
    extra = set(manifest) - allowed
    if extra:
        issues.append("unknown field(s): " + ", ".join(sorted(extra)))
    for key in ("schemaVersion", "maskSetId", "bodyProfileId", "bodyProfileVersion",
                "uvProfileId", "uvProfileVersion"):
        if not isinstance(manifest.get(key), str) or not manifest[key].strip():
            issues.append(f"{key} must be a non-empty string")
    if manifest.get("schemaVersion") != "1.0.0":
        issues.append("schemaVersion must be 1.0.0")
    if not re.fullmatch(r"[a-z0-9][a-z0-9._-]*", str(manifest.get("maskSetId", ""))):
        issues.append("maskSetId must use lowercase letters, digits, dot, underscore or hyphen")
    resolution = manifest.get("resolution")
    if (not isinstance(resolution, list) or len(resolution) != 2
            or any(type(v) is not int or v < 1 for v in resolution)):
        issues.append("resolution must be [positive width, positive height]")
        resolution = None
    elif resolution[0] * resolution[1] > MAX_PIXELS:
        issues.append(f"resolution exceeds safety limit of {MAX_PIXELS} pixels")
    if manifest.get("channel") != "8-bit-grayscale":
        issues.append("channel must be 8-bit-grayscale")
    if manifest.get("maskValueSemantics") != "0=outside,255=full-influence,intermediate=partial-influence":
        issues.append("maskValueSemantics is invalid")
    overlap_policy = manifest.get("overlapPolicy")
    if not isinstance(overlap_policy, str) or overlap_policy not in {"DISALLOW", "ALLOW"}:
        issues.append("overlapPolicy must be DISALLOW or ALLOW")

    required = manifest.get("requiredRegions")
    if (not isinstance(required, list) or not required
            or any(not isinstance(v, str) or v not in REGIONS for v in required)
            or len(set(required)) != len(required)):
        issues.append("requiredRegions must be a non-empty unique list of supported region IDs")
        required = []
    regions = manifest.get("regions")
    if not isinstance(regions, list) or not regions:
        issues.append("regions must be a non-empty array")
        regions = []
    seen_ids: set[str] = set()
    seen_files: set[str] = set()
    pixel_masks: list[tuple[str, bytes]] = []
    total_pixels = resolution[0] * resolution[1] if resolution else 0
    for index, entry in enumerate(regions):
        prefix = f"regions[{index}]"
        if not isinstance(entry, dict):
            issues.append(f"{prefix} must be an object")
            continue
        if set(entry) != {"regionId", "file", "sha256"}:
            issues.append(f"{prefix} must contain only regionId, file and sha256")
        region_id = entry.get("regionId")
        filename = entry.get("file")
        expected_hash = entry.get("sha256")
        if not isinstance(region_id, str) or region_id not in REGIONS:
            issues.append(f"{prefix} has unsupported regionId")
            continue
        if not isinstance(filename, str) or not filename.strip():
            issues.append(f"{prefix} file must be a non-empty string")
            continue
        if region_id in seen_ids:
            issues.append(f"duplicate regionId: {region_id}")
        seen_ids.add(region_id)
        if filename in seen_files:
            issues.append(f"duplicate mask file: {filename}")
        seen_files.add(filename)
        if not isinstance(expected_hash, str) or not re.fullmatch(r"[a-f0-9]{64}", expected_hash):
            issues.append(f"{prefix} sha256 must be 64 lowercase hexadecimal characters")
            continue
        try:
            path = safe_package_file(root, filename)
            if not path.is_file():
                raise UVMaskError(f"mask file does not exist: {filename}")
            if path.suffix.lower() != ".png":
                raise UVMaskError(f"only PNG masks are supported: {filename}")
            with Image.open(path) as opened:
                opened.verify()
            with Image.open(path) as opened:
                if opened.format != "PNG" or opened.mode != "L":
                    raise UVMaskError(f"{filename} must decode as 8-bit grayscale PNG (mode L)")
                if resolution and opened.size != tuple(resolution):
                    raise UVMaskError(f"{filename} dimensions {opened.size} do not match {tuple(resolution)}")
                if opened.width * opened.height > MAX_PIXELS:
                    raise UVMaskError(f"{filename} exceeds pixel safety limit")
                pixels = opened.tobytes()
            actual_hash = sha256_file(path)
            if actual_hash != expected_hash:
                raise UVMaskError(f"{filename} SHA-256 does not match manifest")
            if pixels and not any(pixels):
                raise UVMaskError(f"{filename} is entirely zero; region mask is empty")
            if total_pixels and len(pixels) == total_pixels:
                pixel_masks.append((region_id, pixels))
        except (OSError, ValueError, UVMaskError) as exc:
            issues.append(f"{prefix}: {exc}")

    missing = set(required) - seen_ids
    if missing:
        issues.append("missing required region mask(s): " + ", ".join(sorted(missing)))

    if overlap_policy == "DISALLOW" and len(pixel_masks) > 1:
        active = bytearray(total_pixels)
        for region_id, pixels in pixel_masks:
            overlap = next((i for i, value in enumerate(pixels) if value and active[i]), None)
            if overlap is not None:
                issues.append(f"region masks overlap at pixel index {overlap} (including {region_id})")
                break
            for i, value in enumerate(pixels):
                if value:
                    active[i] = 1

    provenance = manifest.get("provenance")
    if not isinstance(provenance, dict):
        issues.append("provenance must be an object")
    else:
        for key in ("sourceDescription", "licenseId"):
            if not isinstance(provenance.get(key), str) or not provenance[key].strip():
                issues.append(f"provenance.{key} must be a non-empty string")
        for key in ("modificationAllowed", "redistributionAllowed"):
            if not isinstance(provenance.get(key), bool):
                issues.append(f"provenance.{key} must be boolean")
        if provenance.get("modificationAllowed") is not True:
            warnings.append("source modification permission is not confirmed")
        if provenance.get("redistributionAllowed") is not True:
            warnings.append("source redistribution permission is not confirmed")
    review_status = manifest.get("reviewStatus")
    if not isinstance(review_status, str) or review_status not in {"NOT_REVIEWED", "SEMANTICS_REVIEWED"}:
        issues.append("reviewStatus is invalid")
    if review_status != "SEMANTICS_REVIEWED":
        warnings.append("anatomical meaning and UV placement have not been human-reviewed")
    warnings.append("validator checks file integrity and mask structure, not anatomical correctness")
    return {
        "valid": not issues,
        "maskSetId": manifest.get("maskSetId"),
        "issues": issues,
        "warnings": warnings,
        "effectiveStatus": "READY_FOR_HUMAN_REVIEW" if not issues else "HOLD_FOR_REVIEW",
        "semanticReviewGranted": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path, help="directory containing uv-regions.json")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    result = validate_package(args.package)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"UV mask package valid: {result['valid']}")
        print(f"Effective status: {result['effectiveStatus']}")
        for issue in result["issues"]:
            print(f"ERROR: {issue}", file=sys.stderr)
        for warning in result["warnings"]:
            print(f"WARNING: {warning}")
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
